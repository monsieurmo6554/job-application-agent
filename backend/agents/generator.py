"""
Agent 3: Application Generator
Generates tailored cover letter, resume suggestions, and follow-up email.
"""

import os
import json
from openai import OpenAI
from models.schemas import ApplicationState


def generate_application(state: ApplicationState) -> ApplicationState:
    """
    Agent 3: Generates application materials

    Creates:
    - Tailored cover letter
    - Resume bullet point suggestions
    - Follow-up email template
    """

    job_description = state["job_description"]
    cv_text = state["cv_text"]
    required_skills = state.get("required_skills", [])
    ats_keywords = state.get("ats_keywords", [])
    skills_matched = state.get("skills_matched", [])
    projects_to_highlight = state.get("projects_to_highlight", [])
    strengths = state.get("strengths", [])
    match_score = state.get("match_score", 0)
    
    # Create client here to ensure API key is loaded
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    prompt = f"""You are an expert career coach helping a candidate apply for a job.

Job Description:
{job_description[:1500]}

Candidate's Background:
{cv_text[:2000]}

Match Analysis:
- Match Score: {match_score}%
- Skills Matched: {', '.join(skills_matched)}
- Key Strengths: {', '.join(strengths)}
- Projects to Highlight: {', '.join(projects_to_highlight)}
- ATS Keywords to Include: {', '.join(ats_keywords[:10])}

Generate application materials in JSON format:

{{
    "cover_letter": "3-4 paragraph professional cover letter. Make it specific to this job, highlight relevant achievements, and show enthusiasm. Include specific numbers/metrics from the CV. Keep it under 300 words.",
    "resume_suggestions": [
        "Specific bullet point rewrites or additions to emphasize relevant experience",
        "Include ATS keywords naturally",
        "3-5 actionable suggestions"
    ],
    "follow_up_email": "Professional follow-up email template (50-75 words) for after applying. Include placeholder [Company Name] and [Job Title]."
}}

Guidelines:
- Be specific and use actual details from the CV
- Include quantifiable achievements
- Use ATS keywords naturally
- Keep tone professional but warm
- Show genuine interest in the role
"""

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are an expert career coach creating tailored application materials. Always respond with valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=2000,
        )

        # Parse the JSON response
        materials_text = response.choices[0].message.content.strip()

        # Remove markdown code blocks if present
        if materials_text.startswith("```json"):
            materials_text = materials_text[7:-3].strip()
        elif materials_text.startswith("```"):
            materials_text = materials_text[3:-3].strip()

        materials = json.loads(materials_text)

        # Update state with generated materials
        state["cover_letter"] = materials.get("cover_letter", "Unable to generate cover letter")
        state["resume_suggestions"] = materials.get("resume_suggestions", [])
        state["follow_up_email"] = materials.get("follow_up_email", "Unable to generate follow-up email")

        print(f"✅ Agent 3 (Generator): Created cover letter ({len(state['cover_letter'])} chars), {len(state['resume_suggestions'])} suggestions")

    except json.JSONDecodeError as e:
        print(f"❌ JSON parsing error in Agent 3: {e}")
        print(f"Response was: {materials_text}")
        # Provide fallback values
        state["cover_letter"] = f"[Generation failed due to parsing error. Match score: {match_score}%]"
        state["resume_suggestions"] = ["Unable to generate suggestions - please try again"]
        state["follow_up_email"] = "Unable to generate follow-up email"

    except Exception as e:
        print(f"❌ Error in Agent 3 (Generator): {e}")
        # Provide fallback values
        state["cover_letter"] = f"Error generating cover letter: {str(e)}"
        state["resume_suggestions"] = [f"Error: {str(e)}"]
        state["follow_up_email"] = f"Error: {str(e)}"

    return state
