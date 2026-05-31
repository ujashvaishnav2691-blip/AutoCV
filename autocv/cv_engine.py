"""
cv_engine.py – Core AutoCV logic
Author: Ujash Vaishnav

Steps:
1. Extract text from uploaded resume (PDF or TXT)
2. Use Claude/OpenAI to extract ATS keywords from job description
3. Score original resume against keywords
4. Rewrite resume with keywords woven in naturally
5. Score optimised resume
6. Save output
"""

import os
import re
import logging
from pathlib import Path
from anthropic import Anthropic

logger = logging.getLogger(__name__)

KEYWORD_PROMPT = """You are an ATS (Applicant Tracking System) expert.

Analyse this job description and extract ALL important keywords an ATS would scan for.
Return ONLY a JSON object in this exact format, nothing else:
{{
  "hard_skills": ["Python", "FastAPI", "Docker"],
  "soft_skills": ["communication", "leadership"],
  "qualifications": ["Bachelor's degree", "3 years experience"],
  "tools": ["AWS", "Git", "Jira"],
  "job_title_variants": ["Software Engineer", "Backend Developer"]
}}

Job Description:
{job_description}"""

REWRITE_PROMPT = """You are an expert resume writer specialising in ATS optimisation.

Your task: Rewrite the candidate's resume to naturally include the provided keywords.

Rules:
- Keep ALL real experience, dates, companies, and education EXACTLY as given
- Add keywords naturally — weave them into existing bullet points
- Do NOT invent new jobs or qualifications
- Keep the same structure: Summary, Experience, Projects, Education, Skills
- Make bullet points start with strong action verbs
- Each bullet should show impact with numbers where possible
- The skills section should list all relevant keywords
- Keep it to 1 page worth of content

Keywords to include:
{keywords}

Current Resume:
{resume_text}

Return the complete optimised resume text, ready to paste or render."""


class CVEngine:
    def __init__(self):
        api_key = os.getenv("ANTHROPIC_API_KEY") or os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise EnvironmentError("Set ANTHROPIC_API_KEY or OPENAI_API_KEY in your environment.")
        self.client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY")) if os.getenv("ANTHROPIC_API_KEY") else None
        self.use_anthropic = bool(os.getenv("ANTHROPIC_API_KEY"))

    def extract_text(self, file_path: str) -> str:
        """Extract text from PDF or TXT file."""
        path = Path(file_path)
        if path.suffix.lower() == ".pdf":
            try:
                import pypdf
                reader = pypdf.PdfReader(file_path)
                return "\n".join(page.extract_text() or "" for page in reader.pages)
            except ImportError:
                logger.warning("pypdf not installed — treating as text")
        return path.read_text(errors="ignore")

    def score_keywords(self, text: str, keywords: list) -> int:
        """Return percentage of keywords found in text."""
        if not keywords:
            return 0
        text_lower = text.lower()
        found = sum(1 for kw in keywords if kw.lower() in text_lower)
        return round((found / len(keywords)) * 100)

    def _call_claude(self, prompt: str) -> str:
        response = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text

    def _call_openai(self, prompt: str) -> str:
        from openai import OpenAI
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=2000,
            temperature=0.3
        )
        return response.choices[0].message.content

    def _call_ai(self, prompt: str) -> str:
        return self._call_claude(prompt) if self.use_anthropic else self._call_openai(prompt)

    async def optimise(self, resume_path: str, job_description: str, job_id: str, output_dir: str) -> dict:
        # 1. Extract resume text
        resume_text = self.extract_text(resume_path)
        if len(resume_text.strip()) < 50:
            raise ValueError("Could not extract text from resume. Ensure it's a readable PDF or TXT.")

        # 2. Extract keywords from JD
        logger.info("Extracting ATS keywords from job description")
        kw_response = self._call_ai(KEYWORD_PROMPT.format(job_description=job_description))

        import json
        try:
            clean = re.sub(r"```(?:json)?|```", "", kw_response).strip()
            kw_data = json.loads(clean)
        except Exception:
            kw_data = {"hard_skills": [], "soft_skills": [], "qualifications": [], "tools": [], "job_title_variants": []}

        all_keywords = (
            kw_data.get("hard_skills", []) +
            kw_data.get("soft_skills", []) +
            kw_data.get("tools", []) +
            kw_data.get("qualifications", [])
        )

        # 3. Score before
        score_before = self.score_keywords(resume_text, all_keywords)
        logger.info(f"Keyword match before: {score_before}%")

        # 4. Rewrite resume
        logger.info("Rewriting resume with ATS optimisation")
        keywords_str = "\n".join(f"- {kw}" for kw in all_keywords[:40])
        optimised = self._call_ai(REWRITE_PROMPT.format(
            keywords=keywords_str,
            resume_text=resume_text
        ))

        # 5. Score after
        score_after = self.score_keywords(optimised, all_keywords)
        logger.info(f"Keyword match after: {score_after}%")

        # 6. Save output
        output_path = Path(output_dir) / f"{job_id}.txt"
        output_path.write_text(optimised)

        return {
            "keywords": all_keywords[:30],
            "score_before": score_before,
            "score_after": score_after,
            "resume": optimised
        }
