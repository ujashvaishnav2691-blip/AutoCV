# AutoCV ⚡

**AI-powered ATS resume optimiser** — upload your resume + paste a job description → get an ATS-optimised version with the right keywords, instantly.

[![Python](https://img.shields.io/badge/Python-3.11-blue)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green)](https://fastapi.tiangolo.com)
[![Claude](https://img.shields.io/badge/Powered%20by-Claude%20AI-orange)](https://anthropic.com)

---

## The Problem

Over 75% of resumes are rejected by ATS software before a human ever reads them — not because the candidate is unqualified, but because the resume doesn't contain the right keywords.

## The Solution

AutoCV analyses the job description, extracts all ATS-critical keywords, then rewrites your resume to naturally include them — without inventing fake experience.

---

## How It Works

```
Your Resume (PDF/TXT)  ┐
                        ├─→ Claude AI ─→ Keyword Extraction ─→ Resume Rewrite ─→ Optimised Resume
Job Description (text) ┘                                         + ATS Score
```

1. **Extract** — PDF text is parsed from your uploaded resume
2. **Analyse** — Claude extracts hard skills, tools, qualifications, and soft skills from the JD
3. **Score** — Original resume is scored against keywords (%)
4. **Rewrite** — Claude rewrites the resume, weaving in keywords naturally
5. **Re-score** — Optimised resume is scored to show improvement
6. **Download** — Get the result as a text file

---

## Quick Start

### 1. Set your API key

```bash
# Use either Claude (recommended) or OpenAI
export ANTHROPIC_API_KEY="sk-ant-..."
# or
export OPENAI_API_KEY="sk-..."
```

### 2. Install & run

```bash
pip install -r requirements.txt
uvicorn app:app --reload --port 8000
```

### 3. Open the UI

Navigate to http://localhost:8000

---

## API

### POST `/optimise`

Multipart form upload:
- `resume` — PDF or TXT file
- `job_description` — Full text of the job description

```bash
curl -X POST http://localhost:8000/optimise \
  -F "resume=@my_resume.pdf" \
  -F "job_description=We are looking for a Python engineer with FastAPI, Docker, AWS..."
```

**Response:**
```json
{
  "job_id": "cv_1748612345",
  "keywords_found": ["Python", "FastAPI", "Docker", "AWS", "REST APIs", "microservices"],
  "match_score_before": 42,
  "match_score_after": 87,
  "optimised_resume": "Ujash Vaishnav\n...",
  "processing_time_ms": 4231.5,
  "download_url": "/download/cv_1748612345"
}
```

### GET `/download/{job_id}`

Download the optimised resume as a text file.

---

## Project Structure

```
autocv/
├── app.py              # FastAPI routes
├── cv_engine.py        # Core AI optimisation logic
├── static/
│   └── index.html      # Web UI
├── uploads/            # Uploaded resumes (auto-created)
├── outputs/            # Optimised resumes (auto-created)
├── requirements.txt
└── README.md
```

---

## Results

Typical improvement on real job applications:

| Metric | Before | After |
|--------|--------|-------|
| ATS Keyword Match | 30–45% | 75–90% |
| Hard Skills Coverage | 40% | 85%+ |
| Action Verb Usage | Variable | Consistent |

---

## Author

**Ujash Vaishnav** — AI Engineer & Freelance Consultant, London UK  
🔗 [LinkedIn](https://linkedin.com/in/ujash-vaishnav0311) | 💻 [Portfolio](https://ujashvaishnav2691-blip.github.io/Uv0311/)
