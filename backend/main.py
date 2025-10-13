"""
Job Application AI Agent - FastAPI Backend
Multi-agent system for analyzing jobs and generating applications
"""

import time
import os
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from models.schemas import (
    AnalyzeRequest,
    AnalyzeResponse,
    JobAnalysis,
    ResumeMatch,
    ApplicationMaterials
)
from services.workflow import application_agent
from services.pdf_parser import extract_text_from_pdf

# Load environment variables
load_dotenv()

# Create FastAPI app
app = FastAPI(
    title="Job Application AI Agent",
    description="Multi-agent system that analyzes job descriptions and generates tailored applications",
    version="1.0.0"
)

# CORS configuration
allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Job Application AI Agent API",
        "version": "1.0.0",
        "status": "active",
        "agents": ["Job Analyzer", "Resume Matcher", "Application Generator"]
    }


@app.get("/health")
async def health_check():
    """Health check for monitoring"""
    return {"status": "healthy", "timestamp": time.time()}


@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze_application(
    job_description: str = Form(...),
    cv_file: UploadFile = File(...)
):
    """
    Analyze a job description against a CV and generate application materials

    This endpoint runs a 3-agent workflow:
    1. Agent 1: Analyzes the job description
    2. Agent 2: Matches CV against job requirements
    3. Agent 3: Generates cover letter and resume suggestions

    Args:
        job_description: Full job description text
        cv_file: PDF file of the candidate's CV/resume

    Returns:
        Complete analysis and generated application materials
    """

    start_time = time.time()

    try:
        # Validate inputs
        if len(job_description.strip()) < 50:
            raise HTTPException(
                status_code=400,
                detail="Job description is too short (minimum 50 characters)"
            )

        # Check file type
        if not cv_file.filename.lower().endswith('.pdf'):
            raise HTTPException(
                status_code=400,
                detail="CV must be a PDF file"
            )

        # Read and parse PDF
        cv_bytes = await cv_file.read()
        cv_text = extract_text_from_pdf(cv_bytes)

        if cv_text.startswith("Error"):
            raise HTTPException(status_code=400, detail=cv_text)

        if len(cv_text.strip()) < 100:
            raise HTTPException(
                status_code=400,
                detail="Could not extract enough text from PDF. Please ensure it's a text-based PDF."
            )

        print(f"\n🚀 Starting analysis...")
        print(f"📄 Job description: {len(job_description)} chars")
        print(f"📋 CV text: {len(cv_text)} chars")

        # Create initial state
        initial_state = {
            "job_description": job_description,
            "cv_text": cv_text,
            # Initialize empty fields for agents to populate
            "required_skills": [],
            "experience_level": "",
            "red_flags": [],
            "ats_keywords": [],
            "company_culture": "",
            "match_score": 0,
            "skills_matched": [],
            "skills_missing": [],
            "projects_to_highlight": [],
            "strengths": [],
            "cover_letter": "",
            "resume_suggestions": [],
            "follow_up_email": ""
        }

        # Run the workflow (all 3 agents)
        print("\n🤖 Running 3-agent workflow...")
        result = application_agent.invoke(initial_state)

        processing_time = time.time() - start_time
        print(f"\n✅ Analysis complete in {processing_time:.2f}s")

        # Build response
        response = AnalyzeResponse(
            job_analysis=JobAnalysis(
                required_skills=result.get("required_skills", []),
                experience_level=result.get("experience_level", "Not specified"),
                red_flags=result.get("red_flags", []),
                ats_keywords=result.get("ats_keywords", []),
                company_culture=result.get("company_culture", "Not specified")
            ),
            resume_match=ResumeMatch(
                match_score=result.get("match_score", 0),
                skills_matched=result.get("skills_matched", []),
                skills_missing=result.get("skills_missing", []),
                projects_to_highlight=result.get("projects_to_highlight", []),
                strengths=result.get("strengths", [])
            ),
            application_materials=ApplicationMaterials(
                cover_letter=result.get("cover_letter", ""),
                resume_suggestions=result.get("resume_suggestions", []),
                follow_up_email=result.get("follow_up_email", "")
            ),
            processing_time=processing_time
        )

        return response

    except HTTPException:
        raise

    except Exception as e:
        print(f"\n❌ Error in /analyze endpoint: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@app.post("/analyze-text", response_model=AnalyzeResponse)
async def analyze_application_text(request: AnalyzeRequest):
    """
    Alternative endpoint that accepts CV as text instead of PDF

    Useful for testing or when CV is already in text format

    Args:
        request: AnalyzeRequest with job_description and cv_text

    Returns:
        Complete analysis and generated application materials
    """

    start_time = time.time()

    try:
        print(f"\n🚀 Starting text-based analysis...")

        # Create initial state
        initial_state = {
            "job_description": request.job_description,
            "cv_text": request.cv_text,
            "required_skills": [],
            "experience_level": "",
            "red_flags": [],
            "ats_keywords": [],
            "company_culture": "",
            "match_score": 0,
            "skills_matched": [],
            "skills_missing": [],
            "projects_to_highlight": [],
            "strengths": [],
            "cover_letter": "",
            "resume_suggestions": [],
            "follow_up_email": ""
        }

        # Run the workflow
        print("\n🤖 Running 3-agent workflow...")
        result = application_agent.invoke(initial_state)

        processing_time = time.time() - start_time
        print(f"\n✅ Analysis complete in {processing_time:.2f}s")

        # Build response
        response = AnalyzeResponse(
            job_analysis=JobAnalysis(
                required_skills=result.get("required_skills", []),
                experience_level=result.get("experience_level", "Not specified"),
                red_flags=result.get("red_flags", []),
                ats_keywords=result.get("ats_keywords", []),
                company_culture=result.get("company_culture", "Not specified")
            ),
            resume_match=ResumeMatch(
                match_score=result.get("match_score", 0),
                skills_matched=result.get("skills_matched", []),
                skills_missing=result.get("skills_missing", []),
                projects_to_highlight=result.get("projects_to_highlight", []),
                strengths=result.get("strengths", [])
            ),
            application_materials=ApplicationMaterials(
                cover_letter=result.get("cover_letter", ""),
                resume_suggestions=result.get("resume_suggestions", []),
                follow_up_email=result.get("follow_up_email", "")
            ),
            processing_time=processing_time
        )

        return response

    except Exception as e:
        print(f"\n❌ Error in /analyze-text endpoint: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
