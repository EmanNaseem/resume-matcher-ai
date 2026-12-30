
from fastapi.testclient import TestClient
from src.matcher.api.main import app


def test_health_check():
    with TestClient(app) as client:
        response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_successful_matching():
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/match",
            json={
                "candidate_resume": "Python SQL FastAPI Docker pytest",
                "candidate_years_exp": 1.5,
                "job_title": "Junior AI Engineer",
                "required_skills": [
                    "python", "sql", "fastapi"
                ],
                "preferred_skills": ["pytest", "redis"],
                "required_experience_years": 1
            }
        )

    assert response.status_code == 200

    data = response.json()

    assert "score" in data
    assert data["score"] >= 0
    assert data["score"] <= 100
    assert "model_version" in data
    assert "latency_ms" in data
    assert "request_id" in data


def test_missing_required_skill():
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/match",
            json={
                "candidate_resume": "Python and SQL developer",
                "candidate_years_exp": 1,
                "job_title": "AI Engineer",
                "required_skills": [
                    "python", "sql", "docker"
                ],
                "preferred_skills": []
            }
        )

    assert response.status_code == 200

    data = response.json()

    assert "docker" in data["missing_required"]


def test_invalid_payload():
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/match",
            json={
                "candidate_resume": "Python developer",
                "candidate_years_exp": -5,
                "job_title": "Developer",
                "required_skills": ["python"],
                "preferred_skills": []
            }
        )

    assert response.status_code == 422


def test_oversized_skill_input():
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/match",
            json={
                "candidate_resume": "Python developer",
                "candidate_years_exp": 1,
                "job_title": "Developer",
                "required_skills": ["python"] * 101,
                "preferred_skills": []
            }
        )

    assert response.status_code == 422
def test_combined_skill_limit():
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/match",
            json={
                "candidate_resume": "Python developer",
                "candidate_years_exp": 1,
                "job_title": "Developer",
                "required_skills": ["python"] * 60,
                "preferred_skills": ["sql"] * 41
            }
        )

    assert response.status_code == 422

        

