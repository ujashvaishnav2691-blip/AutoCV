"""
AutoCV – ATS-Optimised Resume Generator
Author: Ujash Vaishnav

Upload your resume + paste a job description → get an ATS-optimised
resume with the right keywords, ready to download as PDF.
"""

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
import os, shutil, time, logging
from pathlib import Path

from cv_engine import CVEngine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AutoCV API",
    description="AI-powered ATS resume optimiser. Upload resume + JD → download optimised PDF.",
    version="1.0.0"
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

UPLOAD_DIR = Path("uploads")
OUTPUT_DIR = Path("outputs")
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

engine = CVEngine()

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
def ui():
    with open("static/index.html") as f:
        return f.read()

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/optimise")
async def optimise(
    resume: UploadFile = File(..., description="Your current resume (PDF or TXT)"),
    job_description: str = Form(..., description="Paste the full job description")
):
    """
    Upload resume + job description → returns ATS-optimised resume as JSON.
    Use /download/{job_id} to get the PDF.
    """
    if not job_description.strip():
        raise HTTPException(status_code=400, detail="Job description cannot be empty")

    job_id = f"cv_{int(time.time())}"
    resume_path = UPLOAD_DIR / f"{job_id}_{resume.filename}"

    with open(resume_path, "wb") as f:
        shutil.copyfileobj(resume.file, f)

    logger.info(f"Processing job_id={job_id}")
    start = time.time()
    result = await engine.optimise(str(resume_path), job_description, job_id, str(OUTPUT_DIR))
    elapsed = round((time.time() - start) * 1000, 2)

    return {
        "job_id": job_id,
        "keywords_found": result["keywords"],
        "match_score_before": result["score_before"],
        "match_score_after": result["score_after"],
        "optimised_resume": result["resume"],
        "processing_time_ms": elapsed,
        "download_url": f"/download/{job_id}"
    }

@app.get("/download/{job_id}")
def download(job_id: str):
    """Download the optimised resume as a plain text file."""
    path = OUTPUT_DIR / f"{job_id}.txt"
    if not path.exists():
        raise HTTPException(status_code=404, detail="Resume not found. Run /optimise first.")
    return FileResponse(str(path), media_type="text/plain", filename="optimised_resume.txt")
