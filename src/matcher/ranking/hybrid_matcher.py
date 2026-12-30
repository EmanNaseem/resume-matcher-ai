
import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from ..taxonomy.normalizer import extract_skills


CONFIG_PATH = Path(__file__).with_name("config.json")

@lru_cache(maxsize=1)
def load_config() -> dict[str, Any]:
    """Load and validate scoring configuration."""
    with CONFIG_PATH.open("r", encoding="utf-8") as file:
        config = json.load(file)

    weights = config["weights"]

    if not all(
        isinstance(value, (int, float)) and value >= 0
        for value in weights.values()
    ):
        raise ValueError("Scoring weights must be non-negative numbers.")

    if not abs(sum(weights.values()) - 1.0) < 1e-9:
        raise ValueError("Scoring weights must sum to 1.0.")

    return config


def normalize_skill_list(skills: list[str]) -> set[str]:
    """Convert skill names and aliases into canonical skill names."""
    normalized = set()

    for skill in skills:
        if not isinstance(skill, str):
            raise TypeError("Every skill must be a string.")

        extracted = extract_skills(skill)
        canonical = extracted["canonical_skills"]

        if canonical:
            normalized.update(canonical)
        elif skill.strip():
            normalized.add(skill.strip().lower())

    return normalized


def calculate_coverage(
    required_skills: set[str],
    candidate_skills: set[str]
) -> float:
    """Calculate the proportion of required skills matched."""
    if not required_skills:
        return 1.0

    matched = required_skills.intersection(candidate_skills)

    return len(matched) / len(required_skills)


def calculate_text_similarity(
    resume_text: str,
    job_text: str
) -> float:
    """Calculate TF-IDF cosine similarity."""
    if not resume_text.strip() or not job_text.strip():
        return 0.0

    vectorizer = TfidfVectorizer(
        sublinear_tf=True,
        ngram_range=(1, 2),
        stop_words="english"
    )

    try:
        vectors = vectorizer.fit_transform(
            [resume_text, job_text]
        )

        similarity = cosine_similarity(
            vectors[0:1],
            vectors[1:2]
        )[0][0]

        return float(similarity)

    except ValueError:
        return 0.0


def calculate_experience_alignment(
    candidate_years: float,
    required_years: float
) -> float:
    """Calculate experience alignment between 0 and 1."""
    if candidate_years < 0 or required_years < 0:
        raise ValueError("Experience years cannot be negative.")

    if required_years == 0:
        return 1.0

    return min(candidate_years / required_years, 1.0)


def calculate_match(
    resume_text: str,
    job_text: str,
    required_skills: list[str],
    preferred_skills: list[str],
    candidate_experience_years: float = 0,
    required_experience_years: float = 0
) -> dict[str, Any]:
    """
    Calculate an explainable hybrid resume-job matching score.
    """

    config = load_config()
    weights = config["weights"]

    # Extract candidate skills using existing normalizer.
    candidate_skills = set(
        extract_skills(resume_text)["canonical_skills"]
    )

    # Normalize required and preferred job skills.
    mandatory = normalize_skill_list(required_skills)
    preferred = normalize_skill_list(preferred_skills)

    # Identify matched and missing skills.
    matched_required = mandatory.intersection(candidate_skills)
    missing_required = mandatory - candidate_skills

    matched_preferred = preferred.intersection(candidate_skills)

    # Calculate individual component scores (0–100).
    mandatory_coverage = calculate_coverage(
        mandatory, candidate_skills
    )

    preferred_coverage = calculate_coverage(
        preferred, candidate_skills
    )

    text_similarity = calculate_text_similarity(
        resume_text, job_text
    )

    experience_alignment = calculate_experience_alignment(
        candidate_experience_years,
        required_experience_years
    )

    component_scores = {
        "mandatory_skill_coverage": mandatory_coverage * 100,
        "preferred_skill_coverage": preferred_coverage * 100,
        "text_similarity_cosine": text_similarity * 100,
        "experience_alignment": experience_alignment * 100
    }

    # Calculate weighted contributions.
    contributions = {
        name: component_scores[name] * weights[name]
        for name in weights
    }

    raw_score = sum(contributions.values())

    # Apply mandatory-skill guardrail.
    threshold = config["mandatory_skill_cap_threshold"]
    cap_score = config["mandatory_skill_cap_score"]

    cap_applied = mandatory_coverage < threshold

    final_score = (
        min(raw_score, cap_score)
        if cap_applied
        else raw_score
    )

    return {
        "final_score": round(final_score, 2),
        "raw_score": round(raw_score, 2),
        "mandatory_skill_cap_applied": cap_applied,
        "matched_required_skills": sorted(matched_required),
        "missing_required_skills": sorted(missing_required),
        "matched_preferred_skills": sorted(matched_preferred),
        "component_scores": {
            key: round(value, 2)
            for key, value in component_scores.items()
        },
        "component_contributions": {
            key: round(value, 2)
            for key, value in contributions.items()
        }
    }
