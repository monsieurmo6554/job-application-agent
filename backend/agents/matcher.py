"""
Agent 2: Resume Matcher
Compares the user's CV against job requirements and calculates match score.
"""

import os
import json
from openai import OpenAI
from models.schemas import ApplicationState


def match_resume(state: ApplicationState) -> ApplicationState:
    """
    Agent 2: Matches the resume against job requirements

    Produces:
    - Match score (0-100)
    - Skills matched
    - Skills missing
    - Projects/experience to highlight
    - Key strengths for this role
    """

    job_description = state["job_description"]
    cv_text = state["cv_text"]
    required_skills = state.get("required_skills", [])
    experience_level = state.get("experience_level", "")
    ats_keywords = state.get("ats_keywords", [])
    
    # Create client here to ensure API key is loaded
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    prompt = f"""You are an expert recruiter comparing a candidate's resume against job requirements.

Job Requirements:
- Required Skills: {', '.join(required_skills)}
- Experience Level: {experience_level}
- ATS Keywords: {', '.join(ats_keywords)}

Job Description:
{job_description[:1500]}

Candidate's Resume:
{cv_text}

Analyze how well this candidate matches the job and provide a detailed assessment in JSON format:

{{
    "match_score": 0-100 (integer - be realistic and fair),
    "skills_matched": [list of required skills the candidate has],
    "skills_missing": [list of required skills the candidate lacks],
    "projects_to_highlight": [specific projects or experience from the CV that are most relevant to this job],
    "strengths": [3-5 key strengths this candidate has for this specific role]
}}

Be honest about the match score. Consider:
- Technical skills alignment
- Experience level fit
- Relevant projects/achievements
- Industry experience
- Soft skills mentioned
"""

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are an expert recruiter assessing candidate-job fit. Always respond with valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=1200,
        )

        # Parse the JSON response
        match_text = response.choices[0].message.content.strip()

        # Remove markdown code blocks if present
        if match_text.startswith("```json"):
            match_text = match_text[7:-3].strip()
        elif match_text.startswith("```"):
            match_text = match_text[3:-3].strip()

        match_result = json.loads(match_text)

        # Update state with matching results
        state["match_score"] = match_result.get("match_score", 0)
        state["skills_matched"] = match_result.get("skills_matched", [])
        state["skills_missing"] = match_result.get("skills_missing", [])
        state["projects_to_highlight"] = match_result.get("projects_to_highlight", [])
        state["strengths"] = match_result.get("strengths", [])

        print(f"✅ Agent 2 (Matcher): Match score = {state['match_score']}%, {len(state['skills_matched'])} skills matched")

    except json.JSONDecodeError as e:
        print(f"❌ JSON parsing error in Agent 2: {e}")
        print(f"Response was: {match_text}")
        # Provide fallback values
        state["match_score"] = 0
        state["skills_matched"] = []
        state["skills_missing"] = required_skills
        state["projects_to_highlight"] = ["Unable to parse"]
        state["strengths"] = ["Analysis failed"]

    except Exception as e:
        print(f"❌ Error in Agent 2 (Matcher): {e}")
        # Provide fallback values
        state["match_score"] = 0
        state["skills_matched"] = []
        state["skills_missing"] = required_skills
        state["projects_to_highlight"] = []
        state["strengths"] = [f"Error: {str(e)}"]

    return state
