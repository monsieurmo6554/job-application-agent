"""
Agent 3: Application Generator
Generates tailored cover letter, resume suggestions, and follow-up email.
"""

import json
from models.schemas import ApplicationState
from llm import chat, get_config, parse_json, record_failure, token_budget

# Experiment "grounded": every claim about the candidate must point at CV text.
GROUNDING_RULES = """
Honesty rules (these override every guideline above):
- Every statement about the candidate's skills, experience, employers, projects or numbers must be directly supported by the Candidate's Background text. Never invent metrics, tools, employers or results.
- If the job asks for a skill the CV does not show, do not claim it. You may say the candidate is keen to learn it.
- Add an "evidence" key to the JSON: a list of {"claim": "...", "cv_quote": "exact words copied from the CV"}, one for each factual claim about the candidate in the cover letter. If you cannot quote the CV for a claim, remove the claim from the letter.
"""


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
    config = get_config(state)
    materials_text = ""
    # Original design cut the job ad to 1,500 and the CV to 2,000 characters.
    job_text = job_description if config["fix_inputs"] else job_description[:1500]
    cv_shown = cv_text if config["fix_inputs"] else cv_text[:2000]
    grounding = GROUNDING_RULES if config["grounded"] else ""

    prompt = f"""You are an expert career coach helping a candidate apply for a job.

Job Description:
{job_text}

Candidate's Background:
{cv_shown}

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
{grounding}"""

    try:
        materials_text = chat(
            "You are an expert career coach creating tailored application materials. Always respond with valid JSON.",
            prompt,
            model=config["model"],
            max_tokens=token_budget(config, 3000 if config["grounded"] else 2000),
        )
        materials = parse_json(materials_text, tolerant=config["fix_parsing"])

        # Update state with generated materials
        state["cover_letter"] = materials.get("cover_letter", "Unable to generate cover letter")
        state["resume_suggestions"] = materials.get("resume_suggestions", [])
        state["follow_up_email"] = materials.get("follow_up_email", "Unable to generate follow-up email")
        state["evidence"] = materials.get("evidence", [])

        print(f"✅ Agent 3 (Generator): Created cover letter ({len(state['cover_letter'])} chars), {len(state['resume_suggestions'])} suggestions")

    except json.JSONDecodeError as e:
        record_failure(state, "generator", e)
        print(f"❌ JSON parsing error in Agent 3: {e}")
        print(f"Response was: {materials_text}")
        # Provide fallback values
        state["cover_letter"] = f"[Generation failed due to parsing error. Match score: {match_score}%]"
        state["resume_suggestions"] = ["Unable to generate suggestions - please try again"]
        state["follow_up_email"] = "Unable to generate follow-up email"

    except Exception as e:
        record_failure(state, "generator", e)
        print(f"❌ Error in Agent 3 (Generator): {e}")
        # Provide fallback values
        state["cover_letter"] = f"Error generating cover letter: {str(e)}"
        state["resume_suggestions"] = [f"Error: {str(e)}"]
        state["follow_up_email"] = f"Error: {str(e)}"

    return state
