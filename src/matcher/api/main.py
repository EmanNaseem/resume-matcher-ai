
import time
from contextlib import asynccontextmanager
from uuid import uuid4
from typing import Annotated

from fastapi import FastAPI, Request
from pydantic import BaseModel, ConfigDict, Field

from ..ranking.hybrid_matcher import calculate_match, load_config
from ..taxonomy.normalizer import load_taxonomy


# Request validation
Skill = Annotated[str, Field(min_length=1, max_length=100)]


class MatchRequest(BaseModel):
    from pydantic import model_validator
    @model_validator(mode="after")
    def validate_total_skills(self):
        if len(self.required_skills) + len(self.preferred_skills) > 100:
            raise ValueError("Total skills cannot exceed 100.")
        return self
    model_config = ConfigDict(extra="forbid")

    candidate_resume: str = Field(min_length=1, max_length=20000)
    candidate_years_exp: float = Field(ge=0, le=50)

    job_title: str = Field(min_length=1, max_length=300)
    required_skills: list[Skill] = Field(max_length=100)
    preferred_skills: list[Skill] = Field(max_length=100)

    required_experience_years: float = Field(default=0, ge=0, le=50)


class MatchResponse(BaseModel):
    score: float
    matched_required: list[str]
    missing_required: list[str]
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

    job_text = (
        data.job_title + " " +
        " ".join(data.required_skills) + " " +
        " ".join(data.preferred_skills)
    )

    result = calculate_match(
        resume_text=data.candidate_resume,
        job_text=job_text,
        required_skills=data.required_skills,
        preferred_skills=data.preferred_skills,
        candidate_experience_years=data.candidate_years_exp,
        required_experience_years=data.required_experience_years
    )

    latency_ms = (time.perf_counter() - start_time) * 1000

    return MatchResponse(
        score=result["final_score"],
        matched_required=result["matched_required_skills"],
        missing_required=result["missing_required_skills"],
        model_version=request.app.state.model_version,
        latency_ms=round(latency_ms, 2),
        request_id=request_id
    )
