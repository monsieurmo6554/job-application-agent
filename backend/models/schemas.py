from typing import List, TypedDict
from pydantic import BaseModel, Field


# State that flows through the LangGraph workflow
class ApplicationState(TypedDict):
    """State shared across all agents in the workflow"""
    # Inputs
    job_description: str
    cv_text: str

    # Agent 1 outputs (Job Analyzer)
    required_skills: List[str]
    experience_level: str
    red_flags: List[str]
    ats_keywords: List[str]
    company_culture: str

    # Agent 2 outputs (Resume Matcher)
    match_score: int
    skills_matched: List[str]
    skills_missing: List[str]
    projects_to_highlight: List[str]
    strengths: List[str]

    # Agent 3 outputs (Application Generator)
    cover_letter: str
    resume_suggestions: List[str]
    follow_up_email: str

    # Run settings and bookkeeping (used by the evaluation suite)
    config: dict           # model + experiment switches, see llm.DEFAULT_CONFIG
    failures: List[str]    # agents that fell back to default values, and why
    evidence: List[dict]   # claim -> CV quote pairs (grounded generator only)


# API Request/Response models
class AnalyzeRequest(BaseModel):
    """Request body for /analyze endpoint"""
    job_description: str = Field(..., min_length=50, max_length=10000, description="Full job description text")
    cv_text: str = Field(..., min_length=100, max_length=20000, description="Full CV/resume text")


class JobAnalysis(BaseModel):
    """Job analysis from Agent 1"""
    required_skills: List[str]
    experience_level: str
    red_flags: List[str]
    ats_keywords: List[str]
    company_culture: str


class ResumeMatch(BaseModel):
    """Resume matching from Agent 2"""
    match_score: int = Field(..., ge=0, le=100)
    skills_matched: List[str]
    skills_missing: List[str]
    projects_to_highlight: List[str]
    strengths: List[str]


class ApplicationMaterials(BaseModel):
    """Generated application materials from Agent 3"""
    cover_letter: str
    resume_suggestions: List[str]
    follow_up_email: str


class AnalyzeResponse(BaseModel):
    """Complete response from /analyze endpoint"""
    job_analysis: JobAnalysis
    resume_match: ResumeMatch
    application_materials: ApplicationMaterials
    processing_time: float
