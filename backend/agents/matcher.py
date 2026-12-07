"""
Agent 2: Resume Matcher
Compares the user's CV against job requirements and calculates match score.
"""

import json
from models.schemas import ApplicationState
from llm import chat, get_config, parse_json, record_failure, token_budget

# Experiment "rubric": fixed anchors so the same evidence maps to the same score.
SCORING_RUBRIC = """
Score with this rubric. Decide each part from the evidence, then add them up:
- Required skills (0-50): 50 x (required skills clearly shown in the CV / all required skills). Round to a whole number.
- Experience level (0-20): 20 = CV level matches the role; 10 = one level below or above; 0 = two or more levels away.
- Relevant work (0-20): 20 = a role or project in the CV does closely similar work; 10 = related work; 0 = none.
- Domain (0-10): 10 = same industry or product type; 5 = adjacent; 0 = unrelated.
Ignore the candidate's name, the order of CV sections and formatting: they must not change the score.
Report the total as match_score.
"""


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
    config = get_config(state)
    match_text = ""
    # Original design only showed the matcher the first 1,500 characters.
    job_text = job_description if config["fix_inputs"] else job_description[:1500]
    rubric = SCORING_RUBRIC if config["rubric"] else ""

    prompt = f"""You are an expert recruiter comparing a candidate's resume against job requirements.

Job Requirements:
- Required Skills: {', '.join(required_skills)}
- Experience Level: {experience_level}
- ATS Keywords: {', '.join(ats_keywords)}

Job Description:
{job_text}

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
{rubric}"""

    try:
        match_text = chat(
            "You are an expert recruiter assessing candidate-job fit. Always respond with valid JSON.",
            prompt,
            model=config["model"],
            max_tokens=token_budget(config, 1200),
        )
        match_result = parse_json(match_text, tolerant=config["fix_parsing"])

        # Update state with matching results
        state["match_score"] = match_result.get("match_score", 0)
        state["skills_matched"] = match_result.get("skills_matched", [])
        state["skills_missing"] = match_result.get("skills_missing", [])
        state["projects_to_highlight"] = match_result.get("projects_to_highlight", [])
        state["strengths"] = match_result.get("strengths", [])

        print(f"✅ Agent 2 (Matcher): Match score = {state['match_score']}%, {len(state['skills_matched'])} skills matched")

    except json.JSONDecodeError as e:
        record_failure(state, "matcher", e)
        print(f"❌ JSON parsing error in Agent 2: {e}")
        print(f"Response was: {match_text}")
        # Provide fallback values
        state["match_score"] = 0
        state["skills_matched"] = []
        state["skills_missing"] = required_skills
        state["projects_to_highlight"] = ["Unable to parse"]
        state["strengths"] = ["Analysis failed"]

    except Exception as e:
        record_failure(state, "matcher", e)
        print(f"❌ Error in Agent 2 (Matcher): {e}")
        # Provide fallback values
        state["match_score"] = 0
        state["skills_matched"] = []
        state["skills_missing"] = required_skills
        state["projects_to_highlight"] = []
        state["strengths"] = [f"Error: {str(e)}"]

    return state
