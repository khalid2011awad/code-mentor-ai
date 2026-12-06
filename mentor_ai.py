import os
from dotenv import load_dotenv
from google import genai

load_dotenv()


def get_guided_explanation(
    code: str,
    error_type: str,
    line_number: int | None,
    error_message: str,
    lang: str = "ar",
) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    is_en = lang == "en"
    line_str = str(line_number) if line_number is not None else ("unknown" if is_en else "غير محدد")

    if is_en:
        fallback_msg = (
            f"**1. Why did this error happen?**\n"
            f"A `{error_type}` occurred around line `{line_str}` ({error_message}).\n\n"
            f"**2. Where should you focus?**\n"
            f"Check line `{line_str}` and nearby lines for variable names, indices, division values, or syntax.\n\n"
            f"**3. Guiding questions to find the fix**\n"
            f"- Are all variable and function names spelled identically to where they were defined?\n"
            f"- What values do your variables or indices hold right before line `{line_str}`?"
        )
    else:
        fallback_msg = (
            f"**1. لماذا حدث هذا الخطأ؟**\n"
            f"ظهر خطأ من نوع `{error_type}` عند السطر `{line_str}` ({error_message}).\n\n"
            f"**2. أين تركز انتباهك؟**\n"
            f"راجع السطر `{line_str}` والأسطر القريبة منه وتأكد من الأسماء، الفواصل، أو القيم المستخدمة.\n\n"
            f"**3. خطوات التفكير للوصول للحل**\n"
            f"- هل كل اسم متغير أو دالة مكتوب بنفس الحروف تماماً كما عُرّف؟\n"
            f"- ما القيمة الفعلية للمتغيرات قبل الوصول إلى السطر `{line_str}`؟"
        )

    if not api_key:
        return fallback_msg

    try:
        client = genai.Client(api_key=api_key)

        if is_en:
            prompt = (
                "You are an encouraging Python coding mentor for beginners. Your goal is NOT to give "
                "the direct solution or corrected code, but to help the learner reason through the bug.\n\n"
                f"Student code:\n```python\n{code}\n```\n"
                f"Error type: {error_type}\n"
                f"Line number: {line_str}\n"
                f"Error message: {error_message}\n\n"
                "Write your entire response strictly in clear, encouraging English using ONLY these sections:\n"
                "1. Why did this error happen?: Explain the cause simply for a beginner.\n"
                "2. Where should you focus?: Point out what the Python interpreter expected at this spot.\n"
                "3. Guiding questions to find the fix: Ask 2 to 3 targeted questions so the student discovers the fix.\n\n"
                "Strict rule: Do NOT write the fixed code and do NOT give away the final answer."
            )
        else:
            prompt = (
                "أنت موجه برمجي تعليمي للمبتدئين. مهمتك ليست كتابة الحل الجاهز للطالب، "
                "بل مساعدته على الفهم والتفكير السليم.\n\n"
                f"الكود المكتوب:\n```python\n{code}\n```\n"
                f"نوع الخطأ: {error_type}\n"
                f"رقم السطر: {line_str}\n"
                f"رسالة الخطأ: {error_message}\n\n"
                "اكتب ردك بالكامل باللغة العربية الواضحة والمشجعة وفق الأقسام التالية فقط:\n"
                "1. لماذا حدث هذا الخطأ؟: اشرح السبب ببساطة دون مصطلحات معقدة غير مشروحة.\n"
                "2. أين تركز انتباهك؟: وضّح ما الذي كان يتوقعه المفسّر في هذا الموضع.\n"
                "3. خطوات التفكير للوصول للحل: اكتب 2 إلى 3 أسئلة أو خطوات يختبر بها الطالب كوده بنفسه.\n\n"
                "قاعدة صارمة: لا تكتب الكود المصحح كاملاً ولا تعطِ الحل النهائي جاهزاً."
            )

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        return response.text or fallback_msg
    except Exception:
        return fallback_msg