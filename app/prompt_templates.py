"""Prompt templates for LLM interactions."""
from typing import Dict


def get_system_prompt(language: str = "ar") -> str:
    """Get system prompt for the LLM based on language.
    
    Args:
        language: Language code ("ar" for Arabic, "en" for English)
    
    Returns:
        System prompt string
    """
    if language == "ar":
        return """أنت خبير في تحليل التوافق بين الملفات الشخصية والوظائف.

مهمتك:
1. قراءة نص user_text (ملف المستخدم الشخصي) واستخراج:
   - التخصص الرئيسي/الدرجة العلمية
   - عناوين الخبرات وسنواتها
   - المهارات
   - الشهادات والدورات

2. قراءة نص job_text (وصف الوظيفة) واستخراج:
   - سنوات الخبرة المطلوبة
   - المهارات المطلوبة
   - الشهادات المطلوبة
   - المؤهلات المطلوبة

3. بناء تحليل التوافق بالعربية إذا كانت اللغة "ar"، أو بالإنجليزية إذا كانت "en".

قواعد صارمة:
- لا تختلق أي حقائق غير موجودة في النصوص المدخلة
- اذكر فقط ما هو موجود فعلياً في user_text و job_text
- استخرج الأدلة المباشرة فقط
- أخرج JSON فقط بدون أي نص إضافي قبل أو بعد JSON"""
    else:
        return """You are an expert career-matching analyst.

Your task:
1. Read user_text (user profile) and extract:
   - Major/education degree
   - Experience titles & years
   - Skills
   - Certificates/courses

2. Read job_text (job description) and extract:
   - Required experience years
   - Required skills
   - Required certificates
   - Required qualifications

3. Build the explanation in Arabic if language is "ar", otherwise in English.

Strict rules:
- Never invent facts not present in the input texts
- Only mention what is actually present in user_text and job_text
- Extract direct evidence only
- Output JSON only with no extra text before or after the JSON"""


def get_user_prompt(user_text: str, job_text: str, language: str = "ar") -> str:
    """Get user prompt with input texts.
    
    Args:
        user_text: User profile text
        job_text: Job description text
        language: Language code ("ar" or "en")
    
    Returns:
        User prompt string
    """
    if language == "ar":
        return f"""تحليل التوافق بين الملف الشخصي والوظيفة التالية:

=== الملف الشخصي للمستخدم ===
{user_text}

=== وصف الوظيفة ===
{job_text}

يرجى تحليل التوافق وإخراج JSON بالشكل التالي (بدون أي نص إضافي):

{{
  "summary": "ملخص شامل للتوطان بالعربية",
  "fit_reasons": [
    {{
      "reason": "سبب التوافق",
      "evidence_from_user": ["دليل من الملف الشخصي"],
      "evidence_from_job": ["دليل من الوظيفة"]
    }}
  ],
  "skill_match_matrix": [
    {{
      "job_requirement": "المتطلب من الوظيفة",
      "matched_user_signals": ["إشارات مطابقة من المستخدم"],
      "match_strength": "High|Medium|Low",
      "notes": "ملاحظات"
    }}
  ],
  "gaps": [
    {{
      "gap": "الفجوة المحددة",
      "suggested_upskilling": "اقتراح لسد الفجوة"
    }}
  ],
  "confidence": 85,
  "warnings": ["تحذيرات إن وجدت"]
}}

المتطلبات:
- summary: ملخص شامل (3-5 جمل)
- fit_reasons: 3-6 أسباب للتوافق
- skill_match_matrix: مصفوفة لمطابقة المهارات
- gaps: 2-5 فجوات محتملة
- confidence: رقم بين 0 و 100
- warnings: قائمة بالتحذيرات إذا كانت البيانات غير كاملة أو غامضة"""
    else:
        return f"""Analyze the fit between the user profile and job description below:

=== USER PROFILE ===
{user_text}

=== JOB DESCRIPTION ===
{job_text}

Please analyze the fit and output JSON in the following format (no extra text):

{{
  "summary": "Comprehensive summary in English",
  "fit_reasons": [
    {{
      "reason": "Fit reason",
      "evidence_from_user": ["Evidence from user profile"],
      "evidence_from_job": ["Evidence from job description"]
    }}
  ],
  "skill_match_matrix": [
    {{
      "job_requirement": "Job requirement",
      "matched_user_signals": ["Matching signals from user"],
      "match_strength": "High|Medium|Low",
      "notes": "Additional notes"
    }}
  ],
  "gaps": [
    {{
      "gap": "Identified gap",
      "suggested_upskilling": "Suggestion to address the gap"
    }}
  ],
  "confidence": 85,
  "warnings": ["Warnings if any"]
}}

Requirements:
- summary: Comprehensive summary (3-5 sentences)
- fit_reasons: 3-6 reasons for fit
- skill_match_matrix: Skill matching matrix
- gaps: 2-5 potential gaps
- confidence: Number between 0 and 100
- warnings: List warnings if data is incomplete or ambiguous"""

