"""Pydantic schemas for request/response models."""
from typing import List, Optional, Literal
from pydantic import BaseModel, Field


class ExplainFitRequest(BaseModel):
    """Request model for job fit explanation."""
    user_text: str = Field(..., description="User profile text")
    job_text: str = Field(..., description="Job description text")
    language: Literal["ar", "en"] = Field(default="ar", description="Output language")


class FitReason(BaseModel):
    """A reason why the user fits the job."""
    reason: str = Field(..., description="Explanation of the fit reason")
    evidence_from_user: List[str] = Field(default_factory=list, description="Evidence from user profile")
    evidence_from_job: List[str] = Field(default_factory=list, description="Evidence from job description")


class SkillMatchItem(BaseModel):
    """A skill match between job requirement and user profile."""
    job_requirement: str = Field(..., description="Required skill/requirement from job")
    matched_user_signals: List[str] = Field(default_factory=list, description="Matching signals from user profile")
    match_strength: Literal["High", "Medium", "Low"] = Field(..., description="Strength of the match")
    notes: str = Field(default="", description="Additional notes about the match")


class GapItem(BaseModel):
    """A skill/requirement gap identified."""
    gap: str = Field(..., description="Missing skill or requirement")
    suggested_upskilling: str = Field(..., description="Suggestion for addressing the gap")


class ExplainFitResponse(BaseModel):
    """Response model for job fit explanation."""
    summary: str = Field(..., description="Overall summary of the fit")
    fit_reasons: List[FitReason] = Field(default_factory=list, description="Reasons why the user fits")
    skill_match_matrix: List[SkillMatchItem] = Field(default_factory=list, description="Skill matching details")
    gaps: List[GapItem] = Field(default_factory=list, description="Identified gaps")
    confidence: int = Field(..., ge=0, le=100, description="Confidence score (0-100)")
    warnings: List[str] = Field(default_factory=list, description="Warning messages if any")

