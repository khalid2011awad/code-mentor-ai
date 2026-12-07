import ast
import base64
import contextlib
import traceback
from io import StringIO
from pathlib import Path
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
LOGO_PATH = BASE_DIR / "logo.png"

EMBLEM_CANDIDATES = [
    BASE_DIR / "emblem.png",
    BASE_DIR / "school_emblem.png",
    BASE_DIR / "moe_logo.png",
    BASE_DIR / "806335689_2791343517929187_5286698868737035979_n.jpg",
]
EMBLEM_PATH = next((p for p in EMBLEM_CANDIDATES if p.exists()), None)


def get_base64_image(img_path: Path | None) -> str:
    if not img_path or not img_path.exists():
        return ""
    return base64.b64encode(img_path.read_bytes()).decode("utf-8")


def get_image_mime(img_path: Path | None) -> str:
    if not img_path:
        return "image/png"
    suffix = img_path.suffix.lower()
    if suffix in [".jpg", ".jpeg"]:
        return "image/jpeg"
    if suffix == ".webp":
        return "image/webp"
    return "image/png"


st.set_page_config(
    page_title="CodeMentor AI",
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else None,
    layout="wide",
    initial_sidebar_state="collapsed",
)

if "lang" not in st.session_state:
    st.session_state.lang = "ar"

if "theme_mode" not in st.session_state:
    st.session_state.theme_mode = "dark"

EXAMPLES = {
    "index": {
        "ar": "📋 IndexError (تجاوز مدى القائمة)",
        "en": "📋 IndexError (Out of Range)",
        "code": """numbers = [10, 20, 30]
for i in range(len(numbers) + 1):
    print(numbers[i])
""",
    },
    "zero": {
        "ar": "➗ ZeroDivisionError (القسمة على صفر)",
        "en": "➗ ZeroDivisionError (Division by Zero)",
        "code": """total = 100
count = 0
average = total / count
print(average)
""",
    },
    "name": {
        "ar": "🏷️ NameError (متغير غير معرّف)",
        "en": "🏷️ NameError (Undefined Variable)",
        "code": """price = 50
discount = 10
final_price = price - discout
print(final_price)
""",
    },
    "syntax": {
        "ar": "✍️ SyntaxError (خطأ في بناء الجملة)",
        "en": "✍️ SyntaxError (Syntax Issue)",
        "code": """print('oo'
""",
    },
    "valid": {
        "ar": "✅ كود صحيح مع طباعة",
        "en": "✅ Valid Code with Output",
        "code": """grades = [80, 90, 88]
avg = sum(grades) / len(grades)
print("Average:", avg)
""",
    },
}

UI_TEXT = {
    "ar": {
        "badge": "🤖 موجه بايثون ذكي",
        "title": "🧠 المحلل والمصحح التفاعلي للأكواد للمبتدئين",
        "subtitle": "✍️ اكتب كود بايثون، 📍 تتبّع موضع الخطأ بدقة، واحصل على 🧭 خطوات حل منظمة وتلميحات ذكية لاكتشاف الحل بنفسك وتنمية مهاراتك البرمجية.",
        "total_errors": "🔢 إجمالي الأخطاء المحللة",
        "top_error": "🔥 الخطأ الأكثر تكراراً",
        "mentor_mode": "🎓 وضع التوجيه التعليمي",
        "mentor_val": "🧭 تدرّجي خطوة بخطوة",
        "freq_title": "📊 سجل الأخطاء الأكثر تكراراً",
        "times_unit": "مرة",
        "report_btn": "📄 إصدار تقرير التطور والأنشطة",
        "report_title": "📑 تقرير التطور والأنشطة",
        "future_title": "🚀 التطوير المستقبلي وقابلية التوسع",
        "future_body": "🌐 يمكن توسيع المشروع مستقبلاً ليشمل التكامل مع المنصات التعليمية والمدارس عبر توفير لوحة تحكم للمعلمين ترصد أكثر المفاهيم التي يخطئ فيها الطلاب، بالإضافة إلى دعم 🎙️ التفاعل الصوتي و🧩 الشرح المرحلي الثلاثي للخطوات الكبرى أو الدوال المتداخلة في الزمن الحقيقي.",
        "examples_title": "⚡ جرّب مثالاً جاهزاً بنقرة واحدة",
        "editor_title": "💻 محرر كود بايثون",
        "analyze_btn": "🚀 تحليل الكود وتوجيهي الآن",
        "result_title": "🎯 نتيجة التحليل وخطوات الحل",
        "waiting_msg": "👈 اكتب كود بايثون أو اختر مثالاً جاهزاً ثم اضغط **🚀 تحليل الكود وتوجيهي الآن** لعرض النتيجة وخطوات الحل هنا.",
        "valid_msg": "✅ الكود سليم وتم تنفيذه دون أخطاء.",
        "output_heading": "📤 مخرجات التنفيذ (Output):",
        "line_word": "📍 السطر",
        "steps_heading": "🧭 خطوات الحل خطوة بخطوة:",
        "lang_btn": "🌐 English",
        "light_btn": "☀️ وضع فاتح",
        "dark_btn": "🌙 وضع داكن",
        "school_name": "🏫 مدرسة أبي تمام الثانوية",
        "made_by": "👨‍💻 صنع بواسطة: خالد عوض القواسمي",
    },
    "en": {
        "badge": "🤖 Smart Python Mentor",
        "title": "🧠 Interactive Code Analyzer and Debugger for Beginners",
        "subtitle": "✍️ Write Python code, 📍 pinpoint error locations accurately, and get 🧭 structured step-by-step guidance to solve issues independently.",
        "total_errors": "🔢 Total Analyzed Errors",
        "top_error": "🔥 Most Frequent Error",
        "mentor_mode": "🎓 Guidance Mode",
        "mentor_val": "🧭 Step-by-Step Guided",
        "freq_title": "📊 Most Frequent Errors Log",
        "times_unit": "times",
        "report_btn": "📄 Generate Progress and Activity Report",
        "report_title": "📑 Progress and Activity Report",
        "future_title": "🚀 Future Development and Scalability",
        "future_body": "🌐 The project can be expanded in the future to integrate with educational platforms and schools through a teacher dashboard tracking recurring student misconceptions, along with 🎙️ voice interaction and 🧩 real-time three-stage explanations for complex steps or nested functions.",
        "examples_title": "⚡ Try a Ready Example in One Click",
        "editor_title": "💻 Python Code Editor",
        "analyze_btn": "🚀 Analyze and Guide Me Now",
        "result_title": "🎯 Analysis and Step-by-Step Solution",
        "waiting_msg": "👉 Write Python code or pick a preset example, then click **🚀 Analyze and Guide Me Now** to view results and steps here.",
        "valid_msg": "✅ The code is valid and executed without errors.",
        "output_heading": "📤 Execution Output:",
        "line_word": "📍 Line",
        "steps_heading": "🧭 Step-by-Step Solution:",
        "lang_btn": "🌐 العربية",
        "light_btn": "☀️ Light Mode",
        "dark_btn": "🌙 Dark Mode",
        "school_name": "🏫 Abi Tammam Secondary School",
        "made_by": "👨‍💻 Created by: Khaled Awad Al-Qawasmi",
    },
}

if "code_input" not in st.session_state:
    st.session_state.code_input = EXAMPLES["index"]["code"]

if "total_fixed" not in st.session_state:
    st.session_state.total_fixed = 30

if "error_counts" not in st.session_state:
    st.session_state.error_counts = {
        "IndexError": 21,
        "NameError": 5,
        "SyntaxError": 4,
    }

if "last_analysis" not in st.session_state:
    st.session_state.last_analysis = None

if "show_report" not in st.session_state:
    st.session_state.show_report = False

is_ar = st.session_state.lang == "ar"
is_dark = st.session_state.theme_mode == "dark"
t = UI_TEXT["ar" if is_ar else "en"]

# لوحة الألوان: 60% أسود - 30% فضي - 10% زهري فاقع (#FF3B5C)
if is_dark:
    BG_MAIN = "#121216"
    BG_CARD = "#1A1A20"
    BG_SUB = "#22222A"
    TEXT_PRIMARY = "#E6E6EC"
    TEXT_SILVER = "#B8B8C4"
    BORDER_SILVER = "#34343F"
else:
    BG_MAIN = "#F2F2F5"
    BG_CARD = "#FFFFFF"
    BG_SUB = "#E8E8EE"
    TEXT_PRIMARY = "#141418"
    TEXT_SILVER = "#4D4D59"
    BORDER_SILVER = "#C8C8D2"

PINK = "#FF3B5C"
PINK_HOVER = "#E02848"

direction = "rtl" if is_ar else "ltr"
text_align = "right" if is_ar else "left"
border_side = "border-right" if is_ar else "border-left"
padding_side = "padding-right" if is_ar else "padding-left"

emblem_b64 = get_base64_image(EMBLEM_PATH)
emblem_mime = get_image_mime(EMBLEM_PATH)

# الشعار ثابت في أعلى الصفحة ولا ينزل أو يصعد مع التمرير؛ يتحرك بين اليمين واليسار فقط مع تغير اللغة
emblem_side_css = "right: 22px; left: auto;" if is_ar else "left: 22px; right: auto;"

if emblem_b64:
    st.markdown(
        f"""
        <div class="pinned-corner-emblem" style="{emblem_side_css}">
            <img src="data:{emblem_mime};base64,{emblem_b64}" alt="School Emblem">
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown(
    f"""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&family=Fira+Code:wght@400;500;600&display=swap');

        html, body, .stApp, [data-testid="stAppViewContainer"], .main {{
            font-family: 'Cairo', sans-serif !important;
            direction: {direction} !important;
            text-align: {text_align} !important;
            background-color: {BG_MAIN} !important;
            color: {TEXT_PRIMARY} !important;
            overflow: visible !important;
        }}

        [data-testid="stAppViewContainer"] {{
            position: relative !important;
            overflow-x: hidden !important;
        }}

        .block-container {{
            padding-top: 2.6rem !important;
            overflow: visible !important;
        }}

        [data-testid="stHorizontalBlock"] {{
            direction: {direction} !important;
        }}

        [data-testid="column"] {{
            direction: {direction} !important;
            text-align: {text_align} !important;
        }}

        .pinned-corner-emblem {{
            position: absolute !important;
            top: 54px !important;
            z-index: 999999 !important;
            background-color: #FFFFFF !important;
            border: 2px solid {PINK} !important;
            border-radius: 12px !important;
            padding: 5px !important;
            box-shadow: 0 4px 14px rgba(0, 0, 0, 0.32) !important;
            pointer-events: none !important;
            width: 72px !important;
            height: 72px !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            overflow: hidden !important;
        }}

        .pinned-corner-emblem img {{
            width: 62px !important;
            height: 62px !important;
            max-width: 62px !important;
            max-height: 62px !important;
            object-fit: contain !important;
            display: block !important;
            border-radius: 8px !important;
        }}

        .hero-box {{
            background-color: {BG_CARD};
            border: 1px solid {BORDER_SILVER};
            border-radius: 14px;
            padding: 20px 24px;
            margin-bottom: 16px;
            direction: {direction};
            text-align: {text_align};
        }}

        .badge-pink {{
            display: inline-block;
            background-color: {PINK};
            color: #FFFFFF;
            font-weight: 800;
            font-size: 0.85rem;
            padding: 4px 12px;
            border-radius: 999px;
            margin-bottom: 8px;
        }}

        .card-box {{
            background-color: {BG_CARD};
            border: 1px solid {BORDER_SILVER};
            border-radius: 12px;
            padding: 16px 18px;
            margin-bottom: 14px;
            direction: {direction};
            text-align: {text_align};
        }}

        .metric-card {{
            background-color: {BG_CARD};
            border: 1px solid {BORDER_SILVER};
            border-radius: 12px;
            padding: 14px 16px;
            height: 100%;
            direction: {direction};
            text-align: {text_align};
        }}

        .metric-label {{
            color: {TEXT_SILVER};
            font-size: 0.88rem;
            font-weight: 600;
            margin-bottom: 6px;
        }}

        .metric-value {{
            color: {TEXT_PRIMARY};
            font-size: 1.55rem;
            font-weight: 800;
        }}

        .bar-track {{
            background-color: {BG_SUB};
            border-radius: 999px;
            height: 10px;
            width: 100%;
            overflow: hidden;
            margin-top: 4px;
            margin-bottom: 12px;
        }}

        .bar-fill {{
            background-color: {PINK};
            height: 100%;
            border-radius: 999px;
        }}

        .error-banner {{
            background-color: {BG_SUB};
            {border_side}: 4px solid {PINK};
            {padding_side}: 12px;
            padding-top: 10px;
            padding-bottom: 10px;
            border-radius: 8px;
            margin-bottom: 10px;
            direction: {direction};
            text-align: {text_align};
        }}

        .step-card {{
            background-color: {BG_SUB};
            {border_side}: 4px solid {PINK};
            border-radius: 8px;
            padding: 10px 14px;
            margin-top: 8px;
            margin-bottom: 8px;
            direction: {direction};
            text-align: {text_align};
        }}

        .footer-box {{
            background-color: {BG_CARD};
            border: 1px solid {BORDER_SILVER};
            border-radius: 14px;
            padding: 16px 24px;
            margin-top: 20px;
            margin-bottom: 12px;
            direction: {direction};
            text-align: center;
        }}

        .footer-row {{
            display: flex;
            flex-wrap: wrap;
            justify-content: center;
            align-items: center;
            gap: 10px;
            line-height: 1.7;
        }}

        .emoji-badge {{
            display: inline-block;
            font-size: 1.05em;
            line-height: 1;
            vertical-align: -0.12em;
        }}

        .stButton > button[kind="primary"] {{
            background-color: {PINK} !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 10px !important;
            font-weight: 800 !important;
            padding: 0.55rem 1.2rem !important;
        }}

        .stButton > button[kind="primary"]:hover {{
            background-color: {PINK_HOVER} !important;
        }}

        .stButton > button[kind="secondary"] {{
            background-color: {BG_CARD} !important;
            color: {TEXT_PRIMARY} !important;
            border: 1px solid {BORDER_SILVER} !important;
            border-radius: 10px !important;
            font-weight: 700 !important;
        }}

        .stButton > button[kind="secondary"]:hover {{
            border-color: {PINK} !important;
            color: {PINK} !important;
        }}

        textarea {{
            font-family: 'Fira Code', monospace !important;
            direction: ltr !important;
            text-align: left !important;
            background-color: {BG_SUB} !important;
            color: {TEXT_PRIMARY} !important;
            border: 1px solid {BORDER_SILVER} !important;
            border-radius: 10px !important;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)


def run_code_analysis(code_str: str) -> dict:
    findings = []
    stdout_buf = StringIO()
    output_text = ""
    syntax_valid = True

    try:
        ast.parse(code_str)
    except SyntaxError as exc:
        syntax_valid = False
        line_num = exc.lineno or 1
        raw_msg = str(exc.msg)

        if "was never closed" in raw_msg or "EOF" in raw_msg:
            detail_ar = f"🔒 يوجد قوس أو علامة تنصيص مفتوحة في السطر {line_num} ولم يتم إغلاقها ({raw_msg})."
            detail_en = f"🔒 An opening parenthesis, bracket, or quote on line {line_num} was never closed ({raw_msg})."
            steps_ar = [
                ("🔎 الخطوة 1: تحديد موضع الفتح", f"انتقل إلى السطر {line_num} وابحث عن القوس المفتوح '(' أو علامة التنصيص التي بدأت بها العبارة."),
                ("🛠️ الخطوة 2: إغلاق الرمز الناقص", "أضف قوس الإغلاق ')' أو علامة التنصيص المطابقة في نهاية العبارة (مثلاً: print('oo'))."),
                ("✅ الخطوة 3: إعادة التحقق والتشغيل", "اضغط على زر التحليل مرة أخرى للتأكد من اختفاء الخطأ النحوي وظهور المخرجات."),
            ]
            steps_en = [
                ("🔎 Step 1: Locate the Opening Symbol", f"Go to line {line_num} and find the opening parenthesis '(' or quote that starts the expression."),
                ("🛠️ Step 2: Close the Missing Symbol", "Add the matching closing parenthesis ')' or quote at the end of the statement (e.g., print('oo'))."),
                ("✅ Step 3: Re-analyze and Run", "Click the Analyze button again to verify that the syntax error is resolved and output appears."),
            ]
        elif "expected ':'" in raw_msg or "invalid syntax" in raw_msg:
            detail_ar = f"⚠️ يوجد خطأ في صياغة بايثون عند السطر {line_num} ({raw_msg})، غالباً بسبب نقص النقطتين الرأسيتين (:) أو علامة غير متوقعة."
            detail_en = f"⚠️ There is a Python syntax issue on line {line_num} ({raw_msg}), often caused by a missing colon (:) or unexpected token."
            steps_ar = [
                ("🔎 الخطوة 1: فحص السطر المحدد والسطر السابق", f"راجع السطر {line_num} والسطر الذي يسبقه مباشرة للتأكد من اكتمال الجملة البرمجية."),
                ("🛠️ الخطوة 2: التحقق من النقطتين والأقواس", "إذا كانت العبارة تبدأ بـ if أو for أو def، تأكد من وضع النقطتين الرأسيتين (:) في نهاية السطر."),
                ("✅ الخطوة 3: اختبار الكود بعد التعديل", "أعد تشغيل التحليل للتحقق من سلامة البنية النحوية للكود."),
            ]
            steps_en = [
                ("🔎 Step 1: Inspect the Target and Previous Line", f"Check line {line_num} and the line immediately above it for incomplete syntax."),
                ("🛠️ Step 2: Verify Colons and Brackets", "If the line starts with if, for, or def, ensure a colon (:) is placed at the end of the header."),
                ("✅ Step 3: Re-test the Code", "Run the analyzer again to confirm the syntax structure is valid."),
            ]
        else:
            detail_ar = f"⚠️ يوجد خطأ في بناء الجملة عند السطر {line_num}: {raw_msg}."
            detail_en = f"⚠️ Syntax error detected at line {line_num}: {raw_msg}."
            steps_ar = [
                ("🔎 الخطوة 1: تحديد السطر المتأثر", f"توجه مباشرة إلى السطر {line_num} في محرر الكود."),
                ("🛠️ الخطوة 2: تصحيح الصياغة", "راجع علامات الترقيم، المسافات البادئة، والأقواس في هذا السطر."),
                ("✅ الخطوة 3: التحقق النهائي", "أعد الضغط على زر التحليل للتأكد من عمل الكود بنجاح."),
            ]
            steps_en = [
                ("🔎 Step 1: Locate the Affected Line", f"Go directly to line {line_num} in the code editor."),
                ("🛠️ Step 2: Fix the Syntax", "Review punctuation, indentation, and brackets on that line."),
                ("✅ Step 3: Final Verification", "Click Analyze again to confirm the code runs properly."),
            ]

        findings.append(
            {
                "line": line_num,
                "error_type": "SyntaxError",
                "detail_ar": detail_ar,
                "detail_en": detail_en,
                "steps_ar": steps_ar,
                "steps_en": steps_en,
            }
        )

    if syntax_valid:
        try:
            with contextlib.redirect_stdout(stdout_buf):
                exec(code_str, {})
            output_text = stdout_buf.getvalue()
        except Exception as exc:
            err_type = type(exc).__name__
            tb_list = traceback.extract_tb(exc.__traceback__)
            line_no = tb_list[-1].lineno if tb_list else 1

            if err_type == "IndexError":
                detail_ar = f"📏 محاولة الوصول إلى عنصر خارج حدود القائمة في السطر {line_no}."
                detail_en = f"📏 Attempted to access a list element outside its valid index range on line {line_no}."
                steps_ar = [
                    ("🔎 الخطوة 1: معرفة طول القائمة", "تذكّر أن ترقيم العناصر في بايثون يبدأ من 0 وينتهي عند len(list) - 1."),
                    ("🛠️ الخطوة 2: تعديل مدى الحلقة أو الفهرس", "احذف (+ 1) من range(len(numbers) + 1) لتصبح range(len(numbers))."),
                    ("✅ الخطوة 3: إعادة التشغيل والتحقق", "شغّل التحليل للتأكد من طباعة جميع عناصر القائمة دون تجاوز."),
                ]
                steps_en = [
                    ("🔎 Step 1: Check List Boundaries", "Remember Python list indexing starts at 0 and ends at len(list) - 1."),
                    ("🛠️ Step 2: Adjust the Loop Range or Index", "Remove (+ 1) from range(len(numbers) + 1) so it becomes range(len(numbers))."),
                    ("✅ Step 3: Re-run and Verify", "Run the analyzer to ensure all list items print without overflow."),
                ]
            elif err_type == "ZeroDivisionError":
                detail_ar = f"🚫 حدثت عملية قسمة على صفر في السطر {line_no}."
                detail_en = f"🚫 Division by zero occurred on line {line_no}."
                steps_ar = [
                    ("🔎 الخطوة 1: تحديد متغير المقام", f"افحص المتغير الموجود بعد علامة القسمة (/) في السطر {line_no}."),
                    ("🛠️ الخطوة 2: منع القسمة على صفر", "أضف شرطاً if count != 0: قبل القسمة أو أعطِ المقام قيمة صحيحة غير صفرية."),
                    ("✅ الخطوة 3: اختبار النتيجة", "أعد تحليل الكود للتحقق من حساب الناتج بأمان."),
                ]
                steps_en = [
                    ("🔎 Step 1: Identify the Denominator Variable", f"Inspect the variable placed after the division operator (/) on line {line_no}."),
                    ("🛠️ Step 2: Guard Against Zero", "Add a condition like if count != 0: before dividing or assign a non-zero value."),
                    ("✅ Step 3: Test the Result", "Re-analyze the code to confirm safe calculation."),
                ]
            elif err_type == "NameError":
                detail_ar = f"🔎 استخدام اسم متغير غير معرّف في السطر {line_no}: {exc}."
                detail_en = f"🔎 Undefined variable referenced on line {line_no}: {exc}."
                steps_ar = [
                    ("🔎 الخطوة 1: مطابقة اسم المتغير", f"قارن اسم المتغير المكتوب في السطر {line_no} مع الأسماء المعرّفة في الأسطر السابقة."),
                    ("🛠️ الخطوة 2: تصحيح التهجئة أو التعريف", "صحّح الخطأ الإملائي في اسم المتغير (مثلاً discount بدلاً من discout) أو عرّفه مسبقاً."),
                    ("✅ الخطوة 3: إعادة التحقق", "اضغط على زر التحليل للتأكد من تعرف بايثون على المتغير."),
                ]
                steps_en = [
                    ("🔎 Step 1: Compare Variable Names", f"Match the variable name on line {line_no} against variables defined earlier."),
                    ("🛠️ Step 2: Fix Spelling or Define It", "Correct the typo in the variable name (e.g., discount instead of discout) or define it first."),
                    ("✅ Step 3: Re-verify", "Click Analyze to confirm Python recognizes the variable."),
                ]
            else:
                detail_ar = f"⚠️ حدث خطأ أثناء التنفيذ في السطر {line_no} ({err_type}): {exc}."
                detail_en = f"⚠️ Runtime error on line {line_no} ({err_type}): {exc}."
                steps_ar = [
                    ("🔎 الخطوة 1: مراجعة السطر المشار إليه", f"افحص العمليات والقيم المستخدمة في السطر {line_no}."),
                    ("🛠️ الخطوة 2: التحقق من أنواع البيانات", "تأكد من توافق أنواع المتغيرات مع العملية المنفذة."),
                    ("✅ الخطوة 3: إعادة الاختبار", "شغّل التحليل مرة أخرى للتحقق من زوال الخطأ."),
                ]
                steps_en = [
                    ("🔎 Step 1: Inspect the Indicated Line", f"Review the operations and values used on line {line_no}."),
                    ("🛠️ Step 2: Verify Data Types", "Ensure variable types match the intended operation."),
                    ("✅ Step 3: Re-test", "Run the analyzer again to confirm the issue is resolved."),
                ]

            findings.append(
                {
                    "line": line_no,
                    "error_type": err_type,
                    "detail_ar": detail_ar,
                    "detail_en": detail_en,
                    "steps_ar": steps_ar,
                    "steps_en": steps_en,
                }
            )

    return {
        "findings": findings,
        "output": output_text,
    }


def build_report(lang_code: str, total_err: int, top_err: str, counts_dict: dict) -> str:
    if lang_code == "ar":
        lines = [
            "📑 تقرير التطور والأنشطة - المحلل والمصحح التفاعلي للأكواد",
            "🏫 مدرسة أبي تمام الثانوية",
            "👨‍💻 صنع بواسطة: خالد عوض القواسمي",
            f"🔢 إجمالي الأخطاء المحللة: {total_err}",
            f"🔥 الخطأ الأكثر تكراراً: {top_err}",
            "📊 تفاصيل تكرار الأخطاء:",
        ]
        for k, v in counts_dict.items():
            lines.append(f"  • {k}: {v} مرة")
        return "\n".join(lines)

    lines = [
        "📑 Progress and Activity Report - Interactive Code Analyzer and Debugger",
        "🏫 Abi Tammam Secondary School",
        "👨‍💻 Created by: Khaled Awad Al-Qawasmi",
        f"🔢 Total Analyzed Errors: {total_err}",
        f"🔥 Most Frequent Error: {top_err}",
        "📊 Error Frequency Breakdown:",
    ]
    for k, v in counts_dict.items():
        lines.append(f"  • {k}: {v} times")
    return "\n".join(lines)


def render_hero_text() -> None:
    st.markdown(
        f"""
        <div class="hero-box" style="margin-bottom:0; height:100%;">
            <div class="badge-pink">{t['badge']}</div>
            <h1 style="margin:0 0 6px 0; font-size:1.85rem; font-weight:800;">{t['title']}</h1>
            <p style="margin:0; font-size:0.98rem;">{t['subtitle']}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_hero_logo() -> None:
    st.markdown('<div class="card-box" style="padding:10px; margin-bottom:0;">', unsafe_allow_html=True)
    st.image(str(LOGO_PATH), use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)


# الشريط العلوي: يتماشى مع اللغة
if is_ar:
    _, top_controls = st.columns([7.5, 2.5])
else:
    top_controls, _ = st.columns([2.5, 7.5])

with top_controls:
    c_lang, c_theme = st.columns(2)
    with c_lang:
        if st.button(t["lang_btn"], key="btn_lang", use_container_width=True):
            st.session_state.lang = "en" if is_ar else "ar"
            st.rerun()
    with c_theme:
        theme_label = t["light_btn"] if is_dark else t["dark_btn"]
        if st.button(theme_label, key="btn_theme", use_container_width=True):
            st.session_state.theme_mode = "light" if is_dark else "dark"
            st.rerun()

# الترويسة الرئيسية مع اللوجو
if LOGO_PATH.exists():
    col_logo, col_hero = st.columns([1.25, 4.75], gap="medium")
    with col_logo:
        render_hero_logo()
    with col_hero:
        render_hero_text()
else:
    render_hero_text()

st.markdown("<br>", unsafe_allow_html=True)

# صف المؤشرات الثلاثة
top_error = max(st.session_state.error_counts, key=st.session_state.error_counts.get)
m1, m2, m3 = st.columns(3, gap="medium")
with m1:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{t['total_errors']}</div>
            <div class="metric-value">{st.session_state.total_fixed}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with m2:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{t['top_error']}</div>
            <div class="metric-value"><span class="emoji-badge">🚨</span> {top_error}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with m3:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{t['mentor_mode']}</div>
            <div class="metric-value" style="font-size:1.25rem;">{t['mentor_val']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<br>", unsafe_allow_html=True)

# العمودان الرئيسيان
if is_ar:
    col_right_panel, col_left_panel = st.columns([1.15, 1.1], gap="large")
else:
    col_left_panel, col_right_panel = st.columns([1.1, 1.15], gap="large")

with col_left_panel:
    st.markdown('<div class="card-box">', unsafe_allow_html=True)
    st.markdown(f"### {t['examples_title']}")
    ex_items = list(EXAMPLES.items())
    r1_c1, r1_c2 = st.columns(2)
    r2_c1, r2_c2 = st.columns(2)
    r3_c1, _ = st.columns(2)

    slots = [r1_c1, r1_c2, r2_c1, r2_c2, r3_c1]
    for idx, (ex_key, ex_data) in enumerate(ex_items):
        with slots[idx]:
            btn_text = ex_data["ar"] if is_ar else ex_data["en"]
            if st.button(btn_text, key=f"ex_{ex_key}", use_container_width=True):
                st.session_state.code_input = ex_data["code"]
                st.session_state.last_analysis = None
                st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="card-box">', unsafe_allow_html=True)
    st.markdown(f"### {t['editor_title']}")
    code_val = st.text_area(
        t["editor_title"],
        value=st.session_state.code_input,
        height=220,
        label_visibility="collapsed",
    )
    st.session_state.code_input = code_val

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button(t["analyze_btn"], key="btn_analyze", type="primary", use_container_width=True):
        result = run_code_analysis(code_val)
        st.session_state.last_analysis = result
        if result["findings"]:
            first_err = result["findings"][0]["error_type"]
            st.session_state.error_counts[first_err] = st.session_state.error_counts.get(first_err, 0) + 1
            st.session_state.total_fixed += 1
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

with col_right_panel:
    st.markdown('<div class="card-box">', unsafe_allow_html=True)
    st.markdown(f"### {t['result_title']}")

    if st.session_state.last_analysis is None:
        st.info(t["waiting_msg"])
    else:
        res = st.session_state.last_analysis
        if not res["findings"]:
            st.success(t["valid_msg"])
            if res["output"]:
                st.markdown(f"**{t['output_heading']}**")
                st.code(res["output"], language="text")
        else:
            for item in res["findings"]:
                detail_text = item["detail_ar"] if is_ar else item["detail_en"]
                steps_list = item["steps_ar"] if is_ar else item["steps_en"]

                st.markdown(
                    f"""
                    <div class="error-banner">
                        <span class="emoji-badge">🚨</span> <strong>{item['error_type']}</strong> &nbsp;|&nbsp;
                        <strong>{t['line_word']} {item['line']}</strong><br>
                        <span style="display:inline-block; margin-top:6px;">{detail_text}</span>
                    </div>
                    <p style="font-weight:800; margin:10px 0 4px 0;">{t['steps_heading']}</p>
                    """,
                    unsafe_allow_html=True,
                )

                for step_title, step_desc in steps_list:
                    st.markdown(
                        f"""
                        <div class="step-card">
                            <strong>{step_title}</strong><br>
                            <span style="color:{TEXT_SILVER};"><span class="emoji-badge">💡</span> {step_desc}</span>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="card-box">', unsafe_allow_html=True)
    st.markdown(f"### {t['freq_title']}")
    max_val = max(st.session_state.error_counts.values()) if st.session_state.error_counts else 1
    for err_name, count_val in st.session_state.error_counts.items():
        pct = int((count_val / max_val) * 100) if max_val else 0
        st.markdown(
            f"""
            <div style="display:flex; justify-content:space-between; align-items:center; font-size:0.9rem; font-weight:700;">
                <span><span class="emoji-badge">📌</span> {err_name}</span>
                <span><span class="emoji-badge">🔢</span> {count_val} {t['times_unit']}</span>
            </div>
            <div class="bar-track">
                <div class="bar-fill" style="width:{pct}%;"></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if st.button(t["report_btn"], key="btn_report", use_container_width=True):
        st.session_state.show_report = True
    st.markdown("</div>", unsafe_allow_html=True)

    if st.session_state.show_report:
        report_content = build_report(
            st.session_state.lang,
            st.session_state.total_fixed,
            top_error,
            st.session_state.error_counts,
        )
        st.markdown('<div class="card-box">', unsafe_allow_html=True)
        st.markdown(f"### {t['report_title']}")
        st.code(report_content, language="text")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(
        f"""
        <div class="card-box">
            <h3 style="margin-top:0;">{t['future_title']}</h3>
            <p style="margin:0; line-height:1.75;">{t['future_body']}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# التذييل السفلي: محاذاة دقيقة للإيموجي والنصوص بالعربية والإنجليزية
st.markdown(
    f"""
    <div class="footer-box">
        <div class="footer-row" style="font-size:0.98rem; font-weight:800; color:{TEXT_PRIMARY}; margin-bottom:6px;">
            <span><span class="emoji-badge">🏫</span> مدرسة أبي تمام الثانوية</span>
            <span>&bull;</span>
            <span><span class="emoji-badge">👨‍💻</span> صنع بواسطة: خالد عوض القواسمي</span>
        </div>
        <div class="footer-row" style="font-size:0.92rem; font-weight:700; color:{TEXT_SILVER};">
            <span><span class="emoji-badge">🏫</span> Abi Tammam Secondary School</span>
            <span>&bull;</span>
            <span><span class="emoji-badge">👨‍💻</span> Created by: Khaled Awad Al-Qawasmi</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)