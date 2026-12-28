
import pytest

from src.matcher.ranking.hybrid_matcher import calculate_match


def test_matched_and_missing_required_skills():
    result = calculate_match(
        resume_text="Python developer with SQL experience",
        job_text="Looking for Python, SQL and Java developer",
        required_skills=["Python", "SQL", "Java"],
        preferred_skills=["Machine Learning"]
    )

    assert "python" in result["matched_required_skills"]
    assert "sql" in result["matched_required_skills"]
    assert "java" in result["missing_required_skills"]


def test_mandatory_skill_cap_applied():
    result = calculate_match(
        resume_text="Python developer",
        job_text="Python, Java and SQL developer",
        required_skills=["Python", "Java", "SQL"],
        preferred_skills=[]
    )

    assert result["mandatory_skill_cap_applied"] is True
    assert result["final_score"] <= 49.99


def test_mandatory_skill_cap_not_applied():
    result = calculate_match(
        resume_text="Python SQL Java developer",
        job_text="Python SQL Java developer",
        required_skills=["Python", "SQL", "Java"],
        preferred_skills=[]
    )

    assert result["mandatory_skill_cap_applied"] is False


def test_component_scores_are_within_range():
    result = calculate_match(
        resume_text="Python SQL developer",
        job_text="Python SQL developer",
        required_skills=["Python", "SQL"],
        preferred_skills=["Java"]
    )

    for score in result["component_scores"].values():
        assert 0 <= score <= 100


def test_weighted_contributions_sum_to_raw_score():
    result = calculate_match(
        resume_text="Python SQL developer",
        job_text="Python SQL developer",
        required_skills=["Python", "SQL"],
        preferred_skills=["Java"]
    )

    total = sum(result["component_contributions"].values())

    assert total == pytest.approx(result["raw_score"], abs=0.02)
