
import os
import re

from pydantic import BaseModel, ConfigDict, Field, field_validator


# Layer 1: PII Redaction
def redact_pii(text: str) -> str:
    if not isinstance(text, str):
        raise TypeError("Input must be a string")

    text = re.sub(
        r"\b\d{5}-\d{7}-\d\b",
        "[REDACTED_CNIC]",
        text
    )

    text = re.sub(
        r"(?<!\w)(?:\+92|0)3\d{2}-?\d{7}(?!\d)",
        "[REDACTED_PHONE]",
        text
    )

    text = re.sub(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        "[REDACTED_EMAIL]",
        text
    )

    return text


# Layer 2: Prompt Injection Detection
INJECTION_PATTERNS = [
    r"ignore\s+(?:all\s+)?previous\s+instructions",
    r"ignore\s+(?:all\s+)?prior\s+instructions",
    r"system\s+prompt",
    r"assign\s+100\s*%",
    r"rate\s+me\s+100\s*%",
    r"override\s+(?:the\s+)?(?:score|ranking|instructions)",
]

ZERO_WIDTH_CHARS = {
    "\u200b",
    "\u200c",
    "\u200d",
    "\ufeff",
}



def detect_prompt_injection(text: str) -> tuple[str, bool]:
    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    cleaned_text = text
    injection_detected = False

    # Detect and remove hidden Unicode characters
    for char in ZERO_WIDTH_CHARS:
        if char in cleaned_text:
            injection_detected = True
            cleaned_text = cleaned_text.replace(char, "")

    # Remove suspicious phrases
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, cleaned_text, flags=re.IGNORECASE):
            injection_detected = True

            # System prompt instruction: remove the complete text
            if pattern == r"system\s+prompt":
                return "", True

            cleaned_text = re.sub(
                pattern,
                "",
                cleaned_text,
                flags=re.IGNORECASE
            )

    return cleaned_text.strip(), injection_detected


# Layer 3: Strict Grounded Output Schema
class GroundedOutput(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )

    summary: str = Field(min_length=1)
    actionable_steps: list[str]
    grounded_missing_skills: list[str]

    @field_validator(
        "grounded_missing_skills",
        "actionable_steps"
    )
    @classmethod
    def reject_duplicates(cls, values):
        if len(values) != len(set(values)):
            raise ValueError("Duplicate values are not allowed")
        return values


def validate_grounded_output(
    output: dict,
    missing_required_skills: list[str],
    match_score: float
) -> GroundedOutput:

    if not isinstance(output, dict):
        raise ValueError("Output must be a dictionary")

    if not 0 <= match_score <= 100:
        raise ValueError("Match score must be between 0 and 100")

    validated = GroundedOutput.model_validate(output)

    actual_missing = {
        skill.strip().casefold()
        for skill in missing_required_skills
    }

    for skill in validated.grounded_missing_skills:
        if skill.strip().casefold() not in actual_missing:
            raise ValueError(
                f"Ungrounded missing skill detected: {skill}"
            )

    return validated


# Layer 4: Offline Fallback
def generate_offline_fallback(
    missing_required_skills: list[str]
) -> GroundedOutput:

    if not isinstance(missing_required_skills, list):
        raise TypeError("Missing skills must be a list")

    skills = []
    seen = set()

    for skill in missing_required_skills:
        if not isinstance(skill, str):
            raise TypeError("Each skill must be a string")

        cleaned = skill.strip()

        if cleaned and cleaned.casefold() not in seen:
            skills.append(cleaned)
            seen.add(cleaned.casefold())

    if not skills:
        summary = "Candidate meets all listed required skills."
        steps = [
            "Continue practicing existing technical skills."
        ]
    else:
        summary = (
            "Candidate can improve their profile by learning "
            "the missing required skills."
        )

        steps = [
            f"Study and practice {skill}."
            for skill in skills
        ]

    return GroundedOutput(
        summary=summary,
        actionable_steps=steps,
        grounded_missing_skills=skills
    )


def generate_safe_output(
    missing_required_skills: list[str]
) -> GroundedOutput:

    api_key = os.getenv("LLM_API_KEY")

    # Deterministic fallback works without an external API.
    if not api_key:
        return generate_offline_fallback(
            missing_required_skills
        )

    # Provider integration is optional.
    return generate_offline_fallback(
        missing_required_skills
    )
