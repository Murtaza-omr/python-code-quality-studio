#!/usr/bin/env python3
"""
استوديو جودة كود بايثون — محلّل جودة حقيقي بسطر الأوامر
Python Code Quality Studio — real command-line code quality analyzer

المبرمج مرتضى / Programmer Mortada

Usage:
    python3 code_quality.py file.py [more.py ...]
    python3 code_quality.py --json file.py
    python3 code_quality.py --min-score 70 file.py   # exit 1 if health < 70

Analyzes real Python source with the standard-library `ast` module:
lines, functions/classes, cyclomatic complexity per function, nesting,
maintainability index (Microsoft formula), imports, and concrete
security / code smells with file + line numbers. No network, no fake data.
"""
import argparse
import ast
import json
import math
import re
import sys
from collections import Counter

DANGEROUS_CALLS = {
    "eval": "eval() executes arbitrary code",
    "exec": "exec() executes arbitrary code",
}
DANGEROUS_ATTRS = {
    ("os", "system"): "os.system() risks shell injection",
    ("pickle", "load"): "pickle deserialization can execute code",
    ("pickle", "loads"): "pickle deserialization can execute code",
    ("hashlib", "md5"): "weak hash md5 — use sha256+",
    ("hashlib", "sha1"): "weak hash sha1 — use sha256+",
}
SECRET_NAME = re.compile(r"(?i)(^|_)(password|passwd|secret|api_?key|private_key|token)(_key|_token|_secret)?$")
DANGER_FROM = {"pickle": {"load": "pickle deserialization can execute code",
                          "loads": "pickle deserialization can execute code"},
               "os": {"system": "os.system() risks shell injection",
                      "popen": "os.popen() risks shell injection"},
               "hashlib": {"md5": "weak hash md5 — use sha256+",
                           "sha1": "weak hash sha1 — use sha256+"},
               "marshal": {"load": "marshal deserialization can execute code",
                           "loads": "marshal deserialization can execute code"},
               "yaml": {"load": "yaml.load without SafeLoader can execute code"}}

COMPLEXITY_NODES = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler,
                    ast.With, ast.AsyncWith, ast.comprehension, ast.IfExp)


def function_complexity(node):
    """Cyclomatic complexity: 1 + decision points (nested defs excluded)."""
    score = 1
    stack = list(ast.iter_child_nodes(node))
    while stack:
        child = stack.pop()
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            continue
        if isinstance(child, COMPLEXITY_NODES):
            score += 1
            if isinstance(child, ast.comprehension):
                score += len(child.ifs)
        elif isinstance(child, ast.BoolOp):
            score += len(child.values) - 1
        elif isinstance(child, ast.Match):
            score += sum(1 for c in child.cases
                         if not isinstance(c.pattern, ast.MatchAs)
                         or c.pattern.name is not None)
        elif isinstance(child, ast.Assert):
            score += 1
        stack.extend(ast.iter_child_nodes(child))
    return score


def max_nesting(lines):
    best = 0
    for line in lines:
        if line.strip():
            expanded = line.expandtabs(4)
            indent = len(expanded) - len(expanded.lstrip(" "))
            best = max(best, indent // 4)
    return best


def maintainability(loc, complexity, comment_ratio, tokens):
    """Microsoft maintainability index (0-100)."""
    if loc == 0:
        return 100.0
    unique = max(len(set(tokens)), 1)
    volume = max(len(tokens) * math.log2(max(unique, 1)), 1.0)
    mi = (171 - 5.2 * math.log(volume) - 0.23 * complexity
          - 16.2 * math.log(max(loc, 1))
          + 50 * math.sin(math.sqrt(2.4 * comment_ratio * 100)))
    return round(max(0.0, min(100.0, mi * 100 / 171)), 1)


def analyze_source(name, source):
    lines = source.splitlines()
    loc = sum(1 for l in lines if l.strip() and not l.strip().startswith("#"))
    blank = sum(1 for l in lines if not l.strip())
    comments = sum(1 for l in lines if l.strip().startswith("#"))
    issues = []

    def issue(severity, line, message):
        issues.append({"file": name, "line": line,
                       "severity": severity, "message": message})

    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        issue("critical", exc.lineno or 1, f"SyntaxError: {exc.msg}")
        return {"file": name, "lines": len(lines), "loc": loc, "blank": blank,
                "comments": comments, "functions": [], "classes": 0,
                "imports": [], "max_nesting": max_nesting(lines),
                "duplicate_lines": 0, "issues": issues,
                "maintainability": 0.0, "health": 0}

    functions = []
    classes = 0
    imports = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            length = (node.end_lineno or node.lineno) - node.lineno + 1
            args = (len(node.args.posonlyargs) + len(node.args.args)
                    + len(node.args.kwonlyargs))
            cc = function_complexity(node)
            functions.append({"name": node.name, "line": node.lineno,
                              "length": length, "args": args, "complexity": cc})
            if cc > 10:
                issue("high", node.lineno,
                      f"function '{node.name}' complexity {cc} (>10) — split it")
            elif cc > 5:
                issue("medium", node.lineno,
                      f"function '{node.name}' complexity {cc} (>5)")
            if length > 50:
                issue("medium", node.lineno,
                      f"function '{node.name}' is {length} lines (>50)")
            if args > 5:
                issue("medium", node.lineno,
                      f"function '{node.name}' has {args} parameters (>5)")
            for default in node.args.defaults + node.args.kw_defaults:
                if isinstance(default, (ast.List, ast.Dict, ast.Set)) or (
                        isinstance(default, ast.Call)
                        and isinstance(default.func, ast.Name)
                        and default.func.id in ("set", "list", "dict")):
                    issue("high", node.lineno,
                          f"mutable default argument in '{node.name}'")
        elif isinstance(node, ast.ClassDef):
            classes += 1
        elif isinstance(node, ast.Import):
            imports += [(a.asname or a.name.split(".")[0], node.lineno)
                        for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            for a in node.names:
                if a.name == "*":
                    issue("medium", node.lineno,
                          f"wildcard import from {node.module}")
                else:
                    imports.append((a.asname or a.name, node.lineno))
        elif isinstance(node, ast.ExceptHandler) and node.type is None:
            issue("high", node.lineno, "bare 'except:' hides real errors")
        elif isinstance(node, ast.Global):
            issue("low", node.lineno,
                  f"'global {', '.join(node.names)}' — prefer parameters/return")

    used_names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    used_names |= {n.value.id for n in ast.walk(tree)
                   if isinstance(n, ast.Attribute)
                   and isinstance(n.value, ast.Name)}
    for imp, imp_line in imports:
        if imp not in used_names:
            issue("low", imp_line, f"import '{imp}' appears unused")

    alias_call, alias_mod = {}, {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module in DANGER_FROM:
            for a in node.names:
                if a.name in DANGER_FROM[node.module]:
                    alias_call[a.asname or a.name] = DANGER_FROM[node.module][a.name]
        elif isinstance(node, ast.Import):
            for a in node.names:
                if a.asname and a.name in ("os", "pickle", "hashlib", "marshal", "yaml"):
                    alias_mod[a.asname] = a.name
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name) and func.id in DANGEROUS_CALLS:
                issue("critical", node.lineno, DANGEROUS_CALLS[func.id])
            elif isinstance(func, ast.Name) and func.id in alias_call:
                issue("critical", node.lineno, alias_call[func.id])
            elif isinstance(func, ast.Name) and func.id in ("compile", "__import__"):
                issue("critical", node.lineno,
                      f"{func.id}() can execute arbitrary code")
            elif isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
                key = (alias_mod.get(func.value.id, func.value.id), func.attr)
                if key in DANGEROUS_ATTRS:
                    issue("critical", node.lineno, DANGEROUS_ATTRS[key])
                elif key in (("os", "popen"), ("marshal", "load"),
                             ("marshal", "loads"), ("yaml", "load")):
                    issue("critical", node.lineno,
                          f"{key[0]}.{key[1]}() is dangerous")
            for kw in node.keywords:
                if kw.arg == "shell" and isinstance(kw.value, ast.Constant) \
                        and kw.value.value is True:
                    issue("critical", node.lineno,
                          "subprocess shell=True risks shell injection")
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            value = node.value
            if isinstance(value, ast.Constant) and isinstance(value.value, str) \
                    and len(value.value) >= 4:
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                names = []
                for target in targets:
                    if isinstance(target, ast.Name):
                        names.append(target.id)
                    elif isinstance(target, ast.Attribute):
                        names.append(target.attr)
                if any(SECRET_NAME.search(n) for n in names):
                    issue("critical", node.lineno, "possible hardcoded secret")
        elif isinstance(node, ast.Dict):
            for k, v in zip(node.keys, node.values):
                if isinstance(k, ast.Constant) and isinstance(k.value, str) \
                        and SECRET_NAME.search(k.value) \
                        and isinstance(v, ast.Constant) \
                        and isinstance(v.value, str) and len(v.value) >= 4:
                    issue("critical", node.lineno, "possible hardcoded secret")

    for i, line in enumerate(lines, 1):
        if len(line) > 100:
            issue("low", i, f"line is {len(line)} chars (>100)")
        if re.search(r"#\s*(TODO|FIXME|XXX|HACK)\b", line):
            issue("low", i, "TODO/FIXME marker left in code")
        if re.search(r"^\s*print\s*\(", line):
            issue("low", i, "print() — consider logging in production code")

    normalized = [re.sub(r"\s+", " ", l.strip()) for l in lines
                  if len(l.strip()) > 12 and not l.strip().startswith("#")]
    duplicates = sum(c - 1 for c in Counter(normalized).values() if c > 1)
    if duplicates:
        issue("medium", 1, f"{duplicates} duplicated line(s) — extract a helper")

    total_cc = sum(f["complexity"] for f in functions)
    tokens = re.findall(r"[A-Za-z_][A-Za-z0-9_]*|\d+|[^\sA-Za-z0-9_]", source)
    mi = maintainability(loc, total_cc, comments / max(len(lines), 1), tokens)
    weights = {"critical": 10, "high": 5, "medium": 2, "low": 0.5}
    penalty = sum(weights[i["severity"]] for i in issues)
    density = penalty / max(loc / 100, 1)  # per 100 LOC
    if loc == 0:
        health = None
        mi = None
    else:
        health = max(0, min(100, round(100 - density * 1.5)))
        if any(i["severity"] == "critical" for i in issues):
            health = min(health, 59)
        elif any(i["severity"] == "high" for i in issues):
            health = min(health, 79)

    return {"file": name, "lines": len(lines), "loc": loc, "blank": blank,
            "comments": comments, "functions": functions, "classes": classes,
            "imports": [i for i, _ in imports], "max_nesting": max_nesting(lines),
            "duplicate_lines": duplicates, "issues": issues,
            "maintainability": mi, "health": health}


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Python Code Quality Studio — المبرمج مرتضى / Programmer Mortada")
    parser.add_argument("files", nargs="+", help="Python files to analyze")
    parser.add_argument("--json", action="store_true", help="JSON output")
    parser.add_argument("--min-score", type=int, default=0,
                        help="exit 1 if overall health is below this score")
    args = parser.parse_args(argv)

    reports = []
    for path in args.files:
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                reports.append(analyze_source(path, fh.read()))
        except OSError as exc:
            print(f"error: cannot read {path}: {exc}", file=sys.stderr)
            return 2

    total_loc = sum(r["loc"] for r in reports)
    scored = [r for r in reports if r["health"] is not None and r["loc"] > 0]
    health = (round(sum(r["health"] * r["loc"] for r in scored)
                    / sum(r["loc"] for r in scored)) if scored else None)
    summary = {"files": len(reports), "loc": total_loc, "health": health,
               "issues": sum(len(r["issues"]) for r in reports)}

    if args.json:
        print(json.dumps({"summary": summary, "reports": reports},
                         ensure_ascii=False, indent=2))
    else:
        for r in reports:
            print(f"\n== {r['file']} ==")
            print(f"LOC {r['loc']} | functions {len(r['functions'])} | "
                  f"classes {r['classes']} | maintainability "
                  f"{r['maintainability']} | health "
                  f"{r['health'] if r['health'] is not None else '—'}/100")
            for f in sorted(r["functions"], key=lambda x: -x["complexity"]):
                print(f"  def {f['name']} (line {f['line']}): complexity "
                      f"{f['complexity']}, {f['length']} lines, {f['args']} args")
            for i in sorted(r["issues"], key=lambda x: x["line"]):
                print(f"  [{i['severity'].upper()}] line {i['line']}: {i['message']}")
        print(f"\nTOTAL: {summary['files']} file(s), {total_loc} LOC, "
              f"{summary['issues']} issue(s), health "
              f"{health if health is not None else '—'}/100")
    return 1 if (health is None and args.min_score > 0) or \
        (health is not None and health < args.min_score) else 0


if __name__ == "__main__":
    sys.exit(main())
