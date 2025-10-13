# Job Application AI Agent

🤖 **Multi-agent system that analyzes job descriptions and generates tailored applications**

Built with LangGraph, FastAPI, and OpenAI GPT-4.

---

## 🎯 What It Does

This AI agent system helps you apply to jobs faster and smarter by:

1. **Analyzing Job Descriptions** → Extracts requirements, red flags, ATS keywords
2. **Matching Your Resume** → Calculates fit score, identifies gaps
3. **Generating Applications** → Writes cover letters, resume suggestions, follow-up emails

### The 3-Agent Workflow

```
Job Description + Your CV
         ↓
[Agent 1: Job Analyzer]
- Extracts required skills
- Identifies experience level
- Spots red flags
- Finds ATS keywords
         ↓
[Agent 2: Resume Matcher]
- Calculates match score (0-100%)
- Lists skills you have/need
- Suggests projects to highlight
         ↓
[Agent 3: Application Generator]
- Writes tailored cover letter
- Suggests resume improvements
- Creates follow-up email
         ↓
    Complete Application Package
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

### Installation

1. **Clone or download this project**

2. **Set up backend:**
```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Mac/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=your-key-here
```

3. **Set up frontend:**
```bash
cd frontend

# Install dependencies
npm install

# Frontend .env is already configured for local development
# (Points to http://localhost:8000)
```

4. **Run the application:**

Terminal 1 (Backend):
```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate
python main.py
```

Terminal 2 (Frontend):
```bash
cd frontend
npm run dev
```

- Backend API: `http://localhost:8000`
- Frontend App: `http://localhost:5173`

---

## 📖 Usage

### Option 1: Web Interface (Recommended)

1. Start both backend and frontend (see Quick Start above)
2. Open `http://localhost:5173` in your browser
3. Paste job description
4. Upload your CV (PDF)
5. Click "Analyze Application"
6. Get instant results with:
   - Match score and analysis
   - Tailored cover letter
   - Resume suggestions
   - Follow-up email template
   - Copy-to-clipboard functionality

### Option 2: API with PDF Upload

```bash
curl -X POST http://localhost:8000/analyze \
  -F "job_description=Your full job description here..." \
  -F "cv_file=@/path/to/your/cv.pdf"
```

### Option 3: API with Text

```bash
curl -X POST http://localhost:8000/analyze-text \
  -H "Content-Type: application/json" \
  -d '{
    "job_description": "Full job description...",
    "cv_text": "Your CV text..."
  }'
```

### Option 4: Interactive API Testing

Visit `http://localhost:8000/docs` for interactive API documentation (Swagger UI)

---

## 📊 Example Response

```json
{
  "job_analysis": {
    "required_skills": ["Python", "FastAPI", "React", "AWS"],
    "experience_level": "Mid-Level",
    "red_flags": ["Unpaid overtime mentioned", "Vague role responsibilities"],
    "ats_keywords": ["python", "fastapi", "react", "aws", "ci/cd"],
    "company_culture": "Fast-paced startup environment"
  },
  "resume_match": {
    "match_score": 87,
    "skills_matched": ["Python", "FastAPI", "React"],
    "skills_missing": ["AWS", "Kubernetes"],
    "projects_to_highlight": [
      "DriveSwift mobile apps with React + Capacitor",
      "Test automation framework with 400+ tests"
    ],
    "strengths": [
      "Strong Python/FastAPI experience",
      "Mobile app development",
      "CI/CD expertise"
    ]
  },
  "application_materials": {
    "cover_letter": "Dear Hiring Manager, I'm excited to apply...",
    "resume_suggestions": [
      "Emphasize your React + Capacitor mobile apps",
      "Add AWS certification if available",
      "Highlight CI/CD pipeline work"
    ],
    "follow_up_email": "Hi [Hiring Manager], Following up on..."
  },
  "processing_time": 12.4
}
```

---

## 🏗️ Project Structure

```
backend/
├── main.py                    # FastAPI app
├── requirements.txt           # Dependencies
├── .env.example              # Environment template
├── models/
│   └── schemas.py            # Pydantic models & TypedDict state
├── agents/
│   ├── analyzer.py           # Agent 1: Job Analyzer
│   ├── matcher.py            # Agent 2: Resume Matcher
│   └── generator.py          # Agent 3: Application Generator
└── services/
    ├── workflow.py           # LangGraph orchestration
    └── pdf_parser.py         # PDF text extraction

frontend/
├── src/
│   ├── App.jsx               # Main application component
│   ├── components/
│   │   └── Results.jsx       # Results display component
│   ├── services/
│   │   └── api.js            # Backend API integration
│   └── index.css             # TailwindCSS styles
├── package.json              # Node dependencies
└── .env                      # Frontend config (API URL)
```

---

## 🧠 How It Works

### LangGraph Workflow

The system uses [LangGraph](https://langchain-ai.github.io/langgraph/) to orchestrate 3 specialized agents:

```python
# State flows through all agents
class ApplicationState(TypedDict):
    job_description: str
    cv_text: str
    required_skills: List[str]
    match_score: int
    cover_letter: str
    # ... etc
```

**Sequential Flow:**
1. `analyze_job()` → Populates job analysis fields
2. `match_resume()` → Compares CV to job (uses Agent 1's output)
3. `generate_application()` → Creates materials (uses Agent 1 & 2's output)

### Agent 1: Job Analyzer

**Input:** Job description
**Output:** Required skills, experience level, red flags, ATS keywords

Uses GPT-4 to extract structured data from unstructured job postings.

### Agent 2: Resume Matcher

**Input:** Job requirements (from Agent 1) + User's CV
**Output:** Match score, skills matched/missing, projects to highlight

Compares candidate profile against job needs and calculates fit.

### Agent 3: Application Generator

**Input:** Job analysis + Resume match data
**Output:** Cover letter, resume suggestions, follow-up email

Generates personalized application materials using insights from both previous agents.

---

## 💰 Cost Estimation

**Using GPT-4:**

| Agent | Tokens (avg) | Cost per run |
|-------|--------------|--------------|
| Job Analyzer | ~1,500 | $0.045 |
| Resume Matcher | ~1,200 | $0.036 |
| Application Generator | ~2,000 | $0.060 |
| **Total per application** | **~4,700** | **~$0.14** |

**For 50 job applications:** ~$7
**For 100 job applications:** ~$14

**Tip:** Switch to GPT-3.5-Turbo for 10x cost savings (change `model="gpt-4"` to `model="gpt-3.5-turbo"` in agent files). Cost drops to ~$0.005 per application.

---

## 🔧 Configuration

### Environment Variables

```bash
# .env file
OPENAI_API_KEY=your-openai-api-key-here
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173
```

### Model Selection

To use GPT-3.5 instead of GPT-4 (cheaper but slightly lower quality):

Edit `agents/analyzer.py`, `agents/matcher.py`, `agents/generator.py`:

```python
# Change this:
response = client.chat.completions.create(
    model="gpt-4",  # ← Change to "gpt-3.5-turbo"
    ...
)
```

---

## 🚀 Deployment

### Deploy to Railway

1. **Create Railway account** at [railway.app](https://railway.app)

2. **Connect GitHub repo**

3. **Add environment variables:**
   - `OPENAI_API_KEY`
   - `ALLOWED_ORIGINS` (your frontend URL)

4. **Deploy automatically** from main branch

### Deploy to Render

1. **Create Render account** at [render.com](https://render.com)

2. **New Web Service** → Connect repo

3. **Build Command:** `pip install -r requirements.txt`

4. **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`

5. **Add environment variables** in dashboard

---

## 🧪 Testing

### Test with Your Own Resume

1. Save your resume as PDF
2. Find a real job posting you're interested in
3. Copy the full job description

```bash
python main.py

# In another terminal:
curl -X POST http://localhost:8000/analyze \
  -F "job_description=$(cat job_description.txt)" \
  -F "cv_file=@your_resume.pdf"
```

### Test with API Documentation

Visit `http://localhost:8000/docs` and use the interactive Swagger UI to test endpoints.

---

## 📝 Example Use Cases

### 1. Applying to 50 Jobs This Week

Instead of spending 2 hours per application (100 hours total), spend 5 minutes:

1. Copy job description
2. Upload CV once
3. Get tailored cover letter in 15 seconds
4. Copy/paste and customize slightly
5. Apply

**Time saved:** 95 hours → Spend on networking instead!

### 2. Understanding Your Market Fit

Run analysis on 20 dream jobs:
- See which skills keep appearing
- Identify your gaps
- Focus learning on high-impact skills

### 3. A/B Testing Applications

Generate multiple versions:
- Run same job through agent twice
- Get different cover letter angles
- Test which gets better response rates

---

## 🛠️ Troubleshooting

### "OpenAI API key not found"
- Check `.env` file exists
- Verify `OPENAI_API_KEY=` has your actual key
- Restart the server after changing `.env`

### "Could not extract text from PDF"
- Ensure PDF is text-based (not scanned image)
- Try copying text from PDF manually and use `/analyze-text` endpoint

### "JSON parsing error"
- GPT-4 occasionally returns invalid JSON
- Agent has fallback logic - try again
- If persistent, check OpenAI API status

### "Rate limit exceeded"
- OpenAI has rate limits on free tier
- Wait a minute and try again
- Upgrade to paid tier for higher limits

---

## 🎯 Roadmap / Future Features

- [ ] **URL scraping** - Paste LinkedIn/Indeed URL directly
- [ ] **Multi-CV support** - Store multiple resumes, pick best for each job
- [ ] **Job tracking** - Save analyzed jobs and applications
- [ ] **Email integration** - Send applications directly
- [ ] **Browser extension** - Analyze jobs while browsing
- [ ] **Resume builder** - Generate resume from scratch with AI
- [ ] **Interview prep** - Generate likely interview questions
- [ ] **Salary negotiation** - Suggest salary range and talking points

---

## 🤝 Contributing

Built by [Hammed Ogunrinola](https://linkedin.com/in/hammed-ogunrinola-b40303233)

**This project was built as a portfolio piece while job hunting after redundancy.**

If you're a recruiter: I built this in 4 hours. Imagine what I can do with your team! 😉

---

## 📄 License

MIT License - feel free to use for your own job search!

---

## 🙏 Acknowledgments

- **LangGraph** - For the agent orchestration framework
- **FastAPI** - For the blazing-fast API framework
- **OpenAI** - For GPT-4 that powers the agents

---

## 📧 Contact

**Hammed Ogunrinola**
- Email: hammedogunrinola2225@gmail.com
- LinkedIn: [linkedin.com/in/hammed-ogunrinola-b40303233](https://linkedin.com/in/hammed-ogunrinola-b40303233)
- GitHub: [github.com/monsieurmo6554](https://github.com/monsieurmo6554)

**Currently seeking:** QA Engineer, SDET, Mobile Engineer, Full-Stack Engineer roles

---

**Built in 4 hours. Saves 2 hours per application. ROI: Priceless.** 🚀
