"""
Agent 1: Job Analyzer
Analyzes job descriptions to extract requirements, skills, red flags, and ATS keywords.
"""

import os
import json
from openai import OpenAI
from models.schemas import ApplicationState


def analyze_job(state: ApplicationState) -> ApplicationState:
    """
    Agent 1: Analyzes the job description

    Extracts:
    - Required skills
    - Experience level
    - Red flags
    - ATS keywords
    - Company culture indicators
    """

    job_description = state["job_description"]
    
    # Create client here to ensure API key is loaded
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    prompt = f"""You are an expert recruiter and career coach. Analyze this job description in detail.

Job Description:
{job_description}

Provide a comprehensive analysis in JSON format with these exact keys:

{{
    "required_skills": [list of specific technical and soft skills required],
    "experience_level": "Junior/Mid-Level/Senior/Lead/Executive",
    "red_flags": [list of potential concerns like "unpaid overtime", "vague responsibilities", "unrealistic expectations", etc.],
    "ats_keywords": [list of 15-20 keywords that should appear in the resume for ATS scanning],
    "company_culture": "Brief description of the company culture based on language used"
}}

Be specific and actionable. If you see phrases like "fast-paced environment", "wear many hats", or "competitive salary" with no number, flag them.
"""

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are an expert recruiter analyzing job descriptions. Always respond with valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=1500,
        )

        # Parse the JSON response
        analysis_text = response.choices[0].message.content.strip()

        # Remove markdown code blocks if present
        if analysis_text.startswith("```json"):
            analysis_text = analysis_text[7:-3].strip()
        elif analysis_text.startswith("```"):
            analysis_text = analysis_text[3:-3].strip()

        analysis = json.loads(analysis_text)

        # Update state with analysis results
        state["required_skills"] = analysis.get("required_skills", [])
        state["experience_level"] = analysis.get("experience_level", "Not specified")
        state["red_flags"] = analysis.get("red_flags", [])
        state["ats_keywords"] = analysis.get("ats_keywords", [])
        state["company_culture"] = analysis.get("company_culture", "Not specified")

        print(f"✅ Agent 1 (Analyzer): Extracted {len(state['required_skills'])} skills, {len(state['red_flags'])} red flags")

    except json.JSONDecodeError as e:
        print(f"❌ JSON parsing error in Agent 1: {e}")
        print(f"Response was: {analysis_text}")
        # Provide fallback values
        state["required_skills"] = ["Unable to parse"]
        state["experience_level"] = "Not specified"
        state["red_flags"] = ["Analysis failed - please try again"]
        state["ats_keywords"] = []
        state["company_culture"] = "Not specified"

    except Exception as e:
        print(f"❌ Error in Agent 1 (Analyzer): {e}")
        # Provide fallback values
        state["required_skills"] = ["Error occurred"]
        state["experience_level"] = "Not specified"
        state["red_flags"] = [f"Analysis error: {str(e)}"]
        state["ats_keywords"] = []
        state["company_culture"] = "Not specified"

    return state
