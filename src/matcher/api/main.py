
import time
import logging
from contextlib import asynccontextmanager
from uuid import uuid4
from typing import Annotated

from fastapi import FastAPI, Request
from pydantic import BaseModel, ConfigDict, Field, model_validator

from ..ranking.hybrid_matcher import calculate_match, load_config
from ..taxonomy.normalizer import load_taxonomy
from ..safety.guardrails import (
    GroundedOutput,
    redact_pii,
    detect_prompt_injection,
    generate_safe_output
)


logger = logging.getLogger(__name__)


# Sanitize user-provided text before processing
def sanitize_text(text: str) -> str:
    cleaned_text, injection_detected = detect_prompt_injection(text)

    if injection_detected:
        # Never log the original suspicious content
        logger.warning("Prompt injection detected and removed.")

    return redact_pii(cleaned_text)


# Request validation
Skill = Annotated[str, Field(min_length=1, max_length=100)]


class MatchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    candidate_resume: str = Field(min_length=1, max_length=20000)
    candidate_years_exp: float = Field(ge=0, le=50)

    job_title: str = Field(min_length=1, max_length=300)
    required_skills: list[Skill] = Field(max_length=100)
    preferred_skills: list[Skill] = Field(max_length=100)

    required_experience_years: float = Field(default=0, ge=0, le=50)

    @model_validator(mode="after")
    def validate_total_skills(self):
        if len(self.required_skills) + len(self.preferred_skills) > 100:
            raise ValueError("Total skills cannot exceed 100.")
        return self


class MatchResponse(BaseModel):
    score: float
    matched_required: list[str]
    missing_required: list[str]
    feedback: GroundedOutput
    model_version: str
    latency_ms: float
    request_id: str


# Load resources once when the API starts
@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.config = load_config()
    app.state.taxonomy = load_taxonomy()
    app.state.model_version = "hybrid-v1.0"

    yield


app = FastAPI(
    title="Resume Matcher API",
    description="API for explainable resume-job matching.",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/healthz")
def health_check(request: Request):
    return {
        "status": "healthy",
        "model_version": request.app.state.model_version
    }


@app.post("/api/v1/match", response_model=MatchResponse)
def match_candidate(data: MatchRequest, request: Request):

    start_time = time.perf_counter()
    request_id = f"req_{uuid4().hex[:12]}"

    # Layer 1 and 2: redact PII and remove prompt injection
    safe_resume = sanitize_text(data.candidate_resume)
    safe_job_title = sanitize_text(data.job_title)

    safe_required_skills = [
        skill for skill in
        (sanitize_text(s) for s in data.required_skills)
        if skill.strip()
    ]

    safe_preferred_skills = [
        skill for skill in
        (sanitize_text(s) for s in data.preferred_skills)
        if skill.strip()
    ]

    job_text = (
        safe_job_title + " " +
        " ".join(safe_required_skills) + " " +
        " ".join(safe_preferred_skills)
    )

    # Step 1: Calculate the deterministic match score FIRST
    result = calculate_match(
        resume_text=safe_resume,
        job_text=job_text,
        required_skills=safe_required_skills,
        preferred_skills=safe_preferred_skills,
        candidate_experience_years=data.candidate_years_exp,
        required_experience_years=data.required_experience_years
    )

    # Step 2: Give ONLY missing required skills to the feedback generator
    feedback = generate_safe_output(
        result["missing_required_skills"]
    )

    latency_ms = (time.perf_counter() - start_time) * 1000

    # # Step 3: Return score separately from career feedback
    return MatchResponse(
        score=result["final_score"],
        matched_required=result["matched_required_skills"],
        missing_required=result["missing_required_skills"],
        feedback=feedback,
        model_version=request.app.state.model_version,
        latency_ms=round(latency_ms, 2),
        request_id=request_id
    )
