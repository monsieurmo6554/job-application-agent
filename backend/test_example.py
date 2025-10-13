"""
Quick test script to verify the agent works
Run this after setting up your OpenAI API key
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Check if API key is set
if not os.getenv("OPENAI_API_KEY"):
    print("❌ ERROR: OPENAI_API_KEY not found in .env file")
    print("\n👉 Create a .env file with:")
    print("   OPENAI_API_KEY=your-key-here")
    exit(1)

print("✅ OpenAI API key found")

# Import the workflow
from services.workflow import application_agent

# Test with sample data
print("\n🧪 Running test with sample data...")

test_job = """
Senior QA Engineer
TechCorp UK

We're looking for an experienced QA Engineer to join our growing team.

Requirements:
- 5+ years in test automation
- Strong Python and Selenium experience
- Experience with CI/CD (Azure DevOps, GitHub Actions)
- Mobile testing (iOS/Android)
- API testing with Postman
- Agile/Scrum experience

Nice to have:
- Performance testing
- Security testing
- Test framework architecture

We offer competitive salary, remote work, and great team culture.
"""

test_cv = """
Hammed Ogunrinola
Software Engineer in Test

5+ years experience in QA and test automation.

Experience:
- Altitude Angel (2022-Present): Built 400+ automated tests with Selenium
- Bet365 (2019-2022): Automated regression testing

Skills:
- Python, TypeScript, JavaScript
- Selenium, Playwright, Postman
- Azure DevOps, GitHub Actions
- Mobile testing (iOS/Android with Capacitor)
- 6 published mobile apps

Projects:
- DriveSwift: 4-app suite with automated testing
- Test automation frameworks with 85% coverage
"""

initial_state = {
    "job_description": test_job,
    "cv_text": test_cv,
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

print("\n🤖 Running 3-agent workflow...")
print("   This will take 15-30 seconds...")

try:
    result = application_agent.invoke(initial_state)

    print("\n" + "="*60)
    print("📊 RESULTS")
    print("="*60)

    print(f"\n✅ Match Score: {result['match_score']}%")

    print(f"\n📋 Required Skills Found:")
    for skill in result['required_skills'][:5]:
        print(f"   • {skill}")

    print(f"\n🎯 Skills You Have:")
    for skill in result['skills_matched'][:5]:
        print(f"   ✓ {skill}")

    print(f"\n⚠️  Skills You're Missing:")
    for skill in result['skills_missing'][:3]:
        print(f"   ✗ {skill}")

    print(f"\n🚩 Red Flags Detected:")
    for flag in result['red_flags']:
        print(f"   ⚠️  {flag}")

    print(f"\n💪 Your Strengths for This Role:")
    for strength in result['strengths']:
        print(f"   • {strength}")

    print(f"\n📝 Cover Letter Preview:")
    print(f"   {result['cover_letter'][:200]}...")

    print(f"\n📈 Resume Suggestions:")
    for suggestion in result['resume_suggestions'][:3]:
        print(f"   • {suggestion}")

    print("\n" + "="*60)
    print("✅ TEST PASSED! Agent is working correctly.")
    print("="*60)

    print("\n🎉 Ready to use!")
    print("\n👉 Next steps:")
    print("   1. Start the server: python main.py")
    print("   2. Test with a real job posting")
    print("   3. Deploy to Railway")
    print("   4. Post on LinkedIn!")

except Exception as e:
    print(f"\n❌ ERROR: {e}")
    print("\n🔧 Troubleshooting:")
    print("   1. Check your OpenAI API key is valid")
    print("   2. Ensure you have API credits")
    print("   3. Check your internet connection")
    print("   4. Try running again (GPT-4 can be slow)")
