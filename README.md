# Resume Matcher AI

A Python-based AI project designed to explore resume and job matching using synthetic data and explainable matching techniques.

## Project Overview

This project generates realistic synthetic datasets for candidates, job postings, and application outcomes. It also provides a hybrid resume-to-job matching engine exposed through a FastAPI application.

## Dataset Information

| Dataset | Records |
|---|---:|
| Candidates | 300 |
| Job Postings | 60 |
| Application Outcomes | 1,200 |

## Features

- Reproducible synthetic data generation
- Fixed random seed (42)
- Realistic skill variations and messy data
- JSONL dataset storage
- Skill extraction and normalization
- Hybrid resume-to-job matching
- Explainable matching scores and skill results
- FastAPI REST API
- Pydantic request validation
- Automated unit and API testing

## Project Structure

```text
resume-matcher-ai/
├── src/
│   └── matcher/
│       ├── api/
│       │   └── main.py
│       ├── ranking/
│       │   └── hybrid_matcher.py
│       ├── taxonomy/
│       │   └── normalizer.py
│       └── data_gen.py
├── tests/
│   ├── test_api.py
│   ├── test_data_gen.py
│   ├── test_hybrid_matcher.py
│   └── test_normalizer.py
├── data/
│   ├── synthetic/
│   └── taxonomy.json
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Setup Instructions

### 1. Clone Repository

```bash
git clone YOUR_REPOSITORY_URL
cd resume-matcher-ai
```

### 2. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Generate Synthetic Data

```bash
python -m src.matcher.data_gen
```

### 4. Run Tests

```bash
python -m pytest -v
```

## Resume Matching API

The project provides a REST API built with FastAPI for matching candidate resumes with job requirements.

### Available Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/healthz` | Checks API health |
| POST | `/api/v1/match` | Matches a resume against job requirements |

### Start the API

Run this command from the project root:

```bash
python -m uvicorn matcher.api.main:app --reload --app-dir src
```

The API will be available at:

```text
http://127.0.0.1:8000
```

### API Documentation

FastAPI automatically provides interactive Swagger documentation.

Open:

```text
http://127.0.0.1:8000/docs
```

### Example Match Request

**POST** `/api/v1/match`

```json
{
  "candidate_resume": "BSCS graduate skilled in Python, SQL, FastAPI, Docker and pytest",
  "candidate_years_exp": 1.5,
  "job_title": "Junior AI Engineer",
  "required_skills": [
    "python",
    "fastapi",
    "sql",
    "docker"
  ],
  "preferred_skills": [
    "pytest",
    "redis"
  ],
  "required_experience_years": 1
}
```

### Example cURL Request

```bash
curl.exe -X POST "http://127.0.0.1:8000/api/v1/match" -H "Content-Type: application/json" -d "{\"candidate_resume\":\"BSCS graduate skilled in Python, SQL, FastAPI, Docker and pytest\",\"candidate_years_exp\":1.5,\"job_title\":\"Junior AI Engineer\",\"required_skills\":[\"python\",\"fastapi\",\"sql\",\"docker\"],\"preferred_skills\":[\"pytest\",\"redis\"],\"required_experience_years\":1}"
```

### Response Information

The matching endpoint returns:

- **score:** Final matching score.
- **matched_required:** Required skills found in the resume.
- **missing_required:** Required skills missing from the resume.
- **model_version:** Matching engine version.
- **latency_ms:** Request processing time in milliseconds.
- **request_id:** Unique identifier for the request.

### Input Validation

The API uses Pydantic v2 to validate incoming requests.

- Resume text and job title must not be empty.
- Experience values must be within valid ranges.
- Individual skill names must contain 1–100 characters.
- Required and preferred skills combined cannot exceed 100.
- Unexpected request fields are rejected.

## Reproducibility

The generator uses a fixed random seed of 42. Repeated runs with the same seed produce identical synthetic datasets.

## Validation and Testing

The project includes automated tests to verify data generation, skill normalization, matching logic, and API functionality.

### Test Coverage

- **Reproducibility:** Confirms that repeated runs with seed 42 generate identical outputs.
- **Dataset Counts:** Verifies expected candidate, job, and application records.
- **Application References:** Checks that application records reference valid candidates and jobs.
- **Skill Normalization:** Tests skill extraction, aliases, case-insensitivity, and duplicate handling.
- **Hybrid Matching:** Tests matched and missing skills, score calculations, and mandatory skill caps.
- **API Health:** Verifies the health-check endpoint.
- **Successful Matching:** Tests valid resume-matching requests.
- **Input Validation:** Checks invalid and oversized skill inputs.

### Run Tests

```bash
python -m pytest -v
```

### Latest Test Results

**31 tests passed successfully.**

```text
================ 31 passed in 3.90s ================
```

### Expected Dataset Counts

- Candidates: 300
- Job Postings: 60
- Application Outcomes: 1,200

## License

For educational purposes.