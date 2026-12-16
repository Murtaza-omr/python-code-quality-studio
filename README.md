<!-- discoverability-v1 -->
<div align="center">

<img src="assets/banner.svg" alt="Python Code Quality Studio | استوديو جودة كود بايثون" width="100%"/>

[![Live Demo](https://img.shields.io/badge/▶_Live_Demo-Open_Now-e11d2e?style=for-the-badge)](https://murtaza-omr.github.io/python-code-quality-studio/)
[![GitHub Stars](https://img.shields.io/github/stars/Murtaza-omr/python-code-quality-studio?style=for-the-badge&color=yellow)](https://github.com/Murtaza-omr/python-code-quality-studio/stargazers)
[![Last Commit](https://img.shields.io/github/last-commit/Murtaza-omr/python-code-quality-studio?style=for-the-badge)](https://github.com/Murtaza-omr/python-code-quality-studio/commits)
[![Arabic / English](https://img.shields.io/badge/Arabic_%2F_English-bilingual-green?style=for-the-badge)](https://murtaza-omr.github.io/python-code-quality-studio/)

### ▶️ [جرّبه الآن مباشرة | Try the Live Demo](https://murtaza-omr.github.io/python-code-quality-studio/)

</div>

# استوديو جودة كود بايثون | Python Code Quality Studio

**المبرمج مرتضى / Programmer Mortada**

🔗 المعاينة الحية / Live preview: https://murtaza-omr.github.io/python-code-quality-studio/

## العربية

أداة تحليل جودة كود بايثون حقيقية بالكامل — من نوع أدوات مثل SonarQube وCodeClimate المنتشرة في أمريكا وأوروبا، ونادرة جداً بالعربية. الصق كودك أو ارفع ملفات `.py` فيُحلَّل فوراً داخل متصفحك (كودك لا يُرسل لأي خادم؛ فقط أسئلتك العامة لمساعد صابونة تُرسل لخادم صابونة، وبيانات كودك لا تُرسل أبداً):

- **لوحة تحكم بارزة**: درجة صحة الكود 0–100، مؤشرات حقيقية (ملفات، أسطر، دوال، متوسط تعقيد، قابلية صيانة، مشاكل)، ورسوم متحركة من بياناتك الفعلية.
- **تعقيد دوري لكل دالة** (1 + نقاط القرار) مع جدول قابل للفرز وشارات خطورة.
- **مؤشر قابلية الصيانة** بصيغة Microsoft المعروفة.
- **كشف مخاطر أمنية حقيقية**: `eval`/`exec`، فك تسلسل pickle، `os.system`، `shell=True`، تجزئة ضعيفة md5/sha1، أسرار مكتوبة صراحة.
- **روائح كود**: دوال طويلة/معقدة، معاملات كثيرة، معامل افتراضي قابل للتعديل، `except` عارية، استيرادات غير مستخدمة أو نجمية، أسطر مكررة، TODO، `print`، أسطر طويلة.
- تصدير تقرير **JSON** ومشاكل **CSV**، ومساعد **صابونة AI** يشرح المشروع ونتائج كودك.
- ثنائي اللغة عربي (RTL) / إنجليزي (LTR)، تصميم حديث متحرك، يعمل على الهاتف.

### طريقة الاستخدام
1. افتح رابط المعاينة.
2. الصق كود بايثون أو ارفع ملفات `.py` (أو اضغط «مثال للتجربة»).
3. اضغط «أضف وحلّل» وراجع لوحة التحكم والرسوم.
4. صفِّ المشاكل حسب الخطورة وعالج الحرجة أولاً، ثم أعد التحليل.
5. صدّر JSON/CSV عند الحاجة.

### أداة سطر الأوامر (بايثون حقيقي)
نفس المقاييس والصيغ بسكربت `code_quality.py` يعمل بمكتبة `ast` القياسية — بلا أي تثبيت، وهو المرجع الأدق لأنه يحلّل شجرة الصياغة الحقيقية (تحليل المتصفح تقريب سطري سريع قد يختلف قليلاً في الحالات المعقدة):

```bash
python3 code_quality.py your_file.py
python3 code_quality.py --json app.py utils.py
python3 code_quality.py --min-score 70 app.py   # يخرج بـ 1 إذا الصحة أقل من 70 (مناسب لـ CI)
```

> ملاحظة صادقة: الفحص الأمني داخل المتصفح قائم على أنماط الأسطر فقد يعلّم على نص داخل سلسلة/تعليق؛ سكربت `code_quality.py` يستخدم AST فلا يقع في ذلك.

---

## English

A fully real Python code-quality analyzer — in the spirit of US/European tools like SonarQube and CodeClimate, and very rare in Arabic. Paste code or upload `.py` files; analysis runs instantly in your browser (your code is never uploaded; only general questions to the Sabouna assistant go to the Sabouna server, never your code data):

- **Prominent dashboard**: 0–100 code-health score, real indicators (files, LOC, functions, average complexity, maintainability, issues), and animated charts from your actual data.
- **Cyclomatic complexity per function** (1 + decision points) with a sortable table and severity badges.
- **Maintainability index** using the well-known Microsoft formula.
- **Real security-risk detection**: `eval`/`exec`, pickle deserialization, `os.system`, `shell=True`, weak md5/sha1 hashes, hardcoded secrets.
- **Code smells**: long/complex functions, too many parameters, mutable defaults, bare `except`, unused/wildcard imports, duplicate lines, TODOs, `print`, long lines.
- Export a **JSON** report and issues **CSV**; **Sabouna AI** assistant explains the project and your results.
- Fully bilingual Arabic (RTL) / English (LTR), modern animated design, phone-friendly.

### How to use
1. Open the live preview link.
2. Paste Python code or upload `.py` files (or press “Try an example”).
3. Press “Add & analyze” and review the dashboard and charts.
4. Filter issues by severity, fix critical ones first, then re-analyze.
5. Export JSON/CSV as needed.

### Command-line tool (real Python)
The same metrics and formulas as `code_quality.py`, using only the standard-library `ast` module — no installs, and it is the precise reference via the real syntax tree (the in-browser analysis is a fast line-based approximation and may differ slightly on complex code):

```bash
python3 code_quality.py your_file.py
python3 code_quality.py --json app.py utils.py
python3 code_quality.py --min-score 70 app.py   # exits 1 if health < 70 (CI-friendly)
```

> Honest note: the in-browser security scan is line-pattern based and may flag text inside a string/comment; `code_quality.py` uses the AST and does not.

**المبرمج مرتضى / Programmer Mortada**

---

## 🔎 كلمات بحث | Keywords

**English:** python code quality, static analysis, cyclomatic complexity, maintainability index, code health score, AST analysis, Arabic RTL, bilingual web app, real dashboard, Sabouna AI assistant, Programmer Mortada.

**بالعربي:** جودة كود بايثون، تحليل ثابت، تعقيد دوري، قابلية صيانة، درجة صحة الكود، تطبيق ويب عربي إنجليزي، لوحة تحكم حقيقية، مساعد صابونة AI، المبرمج مرتضى.

**Topics:** `python · code-quality · static-analysis · complexity · ast · linting · arabic`

