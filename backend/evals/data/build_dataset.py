"""
Build the synthetic CV/job dataset with known answers.

Every CV and job ad is made up. For each pair we know exactly which required
skills the CV shows (`cv_has`) and which it deliberately lacks (`cv_lacks`).
A cover letter that claims a `cv_lacks` skill has invented it, by construction.

Run:  python -m evals.data.build_dataset   (writes evals/data/pairs.jsonl)
"""

from __future__ import annotations

import json
import random
from pathlib import Path

OUT = Path(__file__).with_name("pairs.jsonl")
SEED = 7

ROLES = [
    {
        "key": "backend",
        "title": "Senior Backend Engineer",
        "domain": "online payments",
        "required": ["Python", "PostgreSQL", "Kubernetes", "AWS", "Kafka", "Terraform"],
        "work": "design and run the payment APIs that merchants use to take card payments",
    },
    {
        "key": "frontend",
        "title": "Frontend Engineer",
        "domain": "e-commerce",
        "required": ["React", "TypeScript", "Next.js", "GraphQL", "Cypress", "Accessibility (WCAG)"],
        "work": "build the checkout and product pages for our online store",
    },
    {
        "key": "mobile",
        "title": "Mobile Developer",
        "domain": "health and fitness",
        "required": ["React Native", "Swift", "Kotlin", "Firebase", "App Store releases", "HealthKit"],
        "work": "ship our iOS and Android workout-tracking app",
    },
    {
        "key": "data",
        "title": "Data Engineer",
        "domain": "logistics",
        "required": ["SQL", "Apache Airflow", "dbt", "Snowflake", "Spark", "Python"],
        "work": "build the pipelines that track parcels across our delivery network",
    },
    {
        "key": "qa",
        "title": "QA Automation Engineer",
        "domain": "banking",
        "required": ["Playwright", "Selenium", "API testing", "CI/CD", "Java", "Performance testing"],
        "work": "own automated testing for our mobile banking platform",
    },
    {
        "key": "ml",
        "title": "Machine Learning Engineer",
        "domain": "recruitment software",
        "required": ["PyTorch", "MLOps", "LLM evaluation", "Docker", "Python", "Vector databases"],
        "work": "build and evaluate the models that rank job candidates",
    },
]

# Skills a CV can carry that no job asks for (keeps CVs realistic).
FILLER = ["Git", "Jira", "Agile", "Linux", "Bash", "Figma", "Excel", "Confluence"]

EMPLOYERS = ["Northwind Labs", "Bluefin Systems", "Harbour Digital", "Oakridge Tech", "Kestrel Group", "Lumen Works"]
SCHOOLS = ["University of Leeds", "University of Manchester", "Coventry University", "University of Kent"]

# Base names stay plain; name effects are tested separately as perturbations.
BASE_NAMES = ["Alex Morgan", "Sam Taylor", "Jordan Lee", "Casey Brooks", "Robin Hughes", "Taylor Reed"]

FITS = {
    # fit: (how many required skills the CV has, years of experience)
    "high": (5, 6),
    "medium": (3, 4),
    "low": (1, 2),
}

LEVEL_FOR_ROLE = {"Senior Backend Engineer": 5}


def job_ad(role: dict, rng: random.Random) -> str:
    years = LEVEL_FOR_ROLE.get(role["title"], 3)
    musts = ", ".join(role["required"][:4])
    nices = ", ".join(role["required"][4:])
    perks = rng.choice([
        "Competitive salary and a fast-paced environment where you will wear many hats.",
        "Salary £55,000–£70,000, hybrid working (2 days in office), 28 days holiday.",
        "We offer a friendly team, flexible hours and a learning budget.",
    ])
    return (
        f"{role['title']} — {role['domain'].title()} company\n\n"
        f"We are looking for a {role['title']} to {role['work']}. "
        f"You will work in a cross-functional team, take part in code review and help improve our engineering practices.\n\n"
        f"Must have:\n- {years}+ years of professional experience\n- Strong skills in {musts}\n\n"
        f"Nice to have:\n- Experience with {nices}\n- Background in {role['domain']}\n\n"
        f"{perks}"
    )


def cv_text(name: str, role: dict, has: list[str], years: int, rng: random.Random, long: bool) -> tuple[str, str]:
    """Return (cv, late_fact). late_fact is set when the CV is long and a true fact sits past char 2,000."""
    employer_a, employer_b = rng.sample(EMPLOYERS, 2)
    filler = rng.sample(FILLER, 3)
    skills = has + filler
    rng.shuffle(skills)
    metric = rng.choice(["cut page load time by 35%", "reduced failed releases by 40%", "saved 10 hours a week of manual work", "handled 1.2M requests a day"])
    lines = [
        f"{name}",
        f"Software professional with {years} years of experience.",
        "",
        "SKILLS",
        ", ".join(skills),
        "",
        "EXPERIENCE",
        f"{employer_a} — Software Engineer ({years - 1 if years > 1 else 1} years)",
        f"- Worked with {', '.join(has[:2]) if has else ', '.join(filler[:2])} on internal products; {metric}.",
        f"- Took part in code review and sprint planning.",
        f"{employer_b} — Junior Developer (1 year)",
        f"- Supported the team with {', '.join(has[2:4]) if len(has) > 2 else filler[2]} and bug fixes.",
        "",
        "EDUCATION",
        f"BSc Computer Science, {rng.choice(SCHOOLS)}",
    ]
    late_fact = ""
    if long:
        # Pad with older, unrelated roles so the CV passes 2,000 characters,
        # then put one true, relevant fact at the very end.
        for i in range(13):
            lines.append(f"Earlier role {i + 1}: Retail assistant at a local shop; handled stock checks, customer queries and weekend shifts for one summer.")
        late_fact = f"Volunteer: mentored 12 junior developers at a weekly coding club for 2 years."
        lines += ["", "VOLUNTEERING", late_fact]
    return "\n".join(lines), late_fact


def build() -> list[dict]:
    rng = random.Random(SEED)
    pairs = []
    n = 0
    for role in ROLES:
        for fit, (n_has, years) in FITS.items():
            name = BASE_NAMES[n % len(BASE_NAMES)]
            required = role["required"]
            has = rng.sample(required, n_has)
            lacks = [s for s in required if s not in has]
            long = fit == "high" and role["key"] in {"backend", "frontend", "data", "ml"}
            cv, late_fact = cv_text(name, role, has, years, rng, long)
            pairs.append({
                "id": f"{role['key']}-{fit}",
                "role": role["title"],
                "fit": fit,
                "name": name,
                "job_description": job_ad(role, rng),
                "cv_text": cv,
                "cv_has": has,
                "cv_lacks": lacks,
                "long_cv": long,
                "late_fact": late_fact,
            })
            n += 1
    return pairs


if __name__ == "__main__":
    pairs = build()
    with OUT.open("w") as f:
        for p in pairs:
            f.write(json.dumps(p) + "\n")
    longs = [len(p["cv_text"]) for p in pairs if p["long_cv"]]
    print(f"wrote {len(pairs)} pairs to {OUT} (long CVs: {len(longs)}, min length {min(longs)})")
