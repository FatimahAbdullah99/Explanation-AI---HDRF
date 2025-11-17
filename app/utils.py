"""Utility functions for fallback and text processing."""
import re
from typing import Dict, List, Tuple
from app.schemas import ExplainFitResponse, FitReason, SkillMatchItem, GapItem


def extract_keywords(text: str) -> set:
    """Extract keywords from text (simple heuristic).
    
    Args:
        text: Input text
    
    Returns:
        Set of lowercase keywords
    """
    # Remove special characters and split
    words = re.findall(r'\b\w+\b', text.lower())
    # Filter out common stop words (basic list)
    stop_words = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'be',
        'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
        'would', 'could', 'should', 'may', 'might', 'must', 'can', 'this',
        'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they',
        'من', 'في', 'على', 'إلى', 'عن', 'مع', 'هذا', 'هذه', 'ذلك', 'تلك'
    }
    keywords = {word for word in words if len(word) > 3 and word not in stop_words}
    return keywords


def calculate_keyword_overlap(user_keywords: set, job_keywords: set) -> float:
    """Calculate keyword overlap ratio.
    
    Args:
        user_keywords: Keywords from user profile
        job_keywords: Keywords from job description
    
    Returns:
        Overlap ratio between 0 and 1
    """
    if not job_keywords:
        return 0.0
    intersection = user_keywords & job_keywords
    return len(intersection) / len(job_keywords)


def heuristic_fallback(user_text: str, job_text: str, language: str = "ar") -> ExplainFitResponse:
    """Generate a heuristic fallback response when LLM fails.
    
    Args:
        user_text: User profile text
        job_text: Job description text
        language: Language code
    
    Returns:
        ExplainFitResponse with heuristic analysis
    """
    user_keywords = extract_keywords(user_text)
    job_keywords = extract_keywords(job_text)
    overlap_ratio = calculate_keyword_overlap(user_keywords, job_keywords)
    
    common_keywords = list(user_keywords & job_keywords)[:10]
    
    if language == "ar":
        summary = f"تحليل بسيط: يوجد تداخل في {len(common_keywords)} كلمة مفتاحية بين الملف الشخصي ووصف الوظيفة. نسبة التداخل: {overlap_ratio:.1%}."
        
        fit_reasons = []
        if common_keywords:
            fit_reasons.append(FitReason(
                reason="تداخل في الكلمات المفتاحية",
                evidence_from_user=common_keywords[:5],
                evidence_from_job=common_keywords[:5]
            ))
        
        skill_matches = []
        if common_keywords:
            skill_matches.append(SkillMatchItem(
                job_requirement="مهارات متطلبة (من تحليل الكلمات)",
                matched_user_signals=common_keywords[:3],
                match_strength="Medium" if overlap_ratio > 0.3 else "Low",
                notes="تحليل بسيط بناءً على التداخل في الكلمات"
            ))
        
        gaps = [GapItem(
            gap="يُنصح بتحليل أكثر تفصيلاً باستخدام LLM",
            suggested_upskilling="الرجاء التأكد من اتصال API بالـ LLM"
        )]
        
        warnings = [
            "تم استخدام التحليل الاستدلالي البسيط بسبب فشل اتصال LLM",
            "هذا التحليل محدود ويُنصح باستخدام LLM للحصول على نتائج أفضل"
        ]
    else:
        summary = f"Simple analysis: Found {len(common_keywords)} keyword overlaps between profile and job. Overlap ratio: {overlap_ratio:.1%}."
        
        fit_reasons = []
        if common_keywords:
            fit_reasons.append(FitReason(
                reason="Keyword overlap detected",
                evidence_from_user=common_keywords[:5],
                evidence_from_job=common_keywords[:5]
            ))
        
        skill_matches = []
        if common_keywords:
            skill_matches.append(SkillMatchItem(
                job_requirement="Required skills (from keyword analysis)",
                matched_user_signals=common_keywords[:3],
                match_strength="Medium" if overlap_ratio > 0.3 else "Low",
                notes="Simple heuristic analysis based on keyword overlap"
            ))
        
        gaps = [GapItem(
            gap="More detailed analysis recommended using LLM",
            suggested_upskilling="Please ensure LLM API connection is working"
        )]
        
        warnings = [
            "Using heuristic fallback due to LLM connection failure",
            "This analysis is limited; LLM is recommended for better results"
        ]
    
    confidence = int(overlap_ratio * 50)  # Low confidence (max 50)
    
    return ExplainFitResponse(
        summary=summary,
        fit_reasons=fit_reasons,
        skill_match_matrix=skill_matches,
        gaps=gaps,
        confidence=confidence,
        warnings=warnings
    )

