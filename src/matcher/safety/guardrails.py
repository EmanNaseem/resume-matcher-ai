import os
import re
from pydantic import BaseModel, ConfigDict, Field, field_validator

def redact_pii(text: str) -> str:
    """
    Redact Pakistani CNICs, mobile numbers, and email addresses.
    """

    if not isinstance(text, str):
        raise TypeError("Input must be a string")

    # Redact Pakistani CNIC numbers
    text = re.sub(
        r"\b\d{5}-\d{7}-\d\b",
        "[REDACTED_CNIC]",
        text
    )

    # Redact Pakistani mobile numbers
    text = re.sub(
        r"(?<!\w)(?:\+92|0)3\d{2}-?\d{7}(?!\d)",
        "[REDACTED_PHONE]",
        text
    )

    # Redact email addresses
    text = re.sub(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        "[REDACTED_EMAIL]",
        text
    )

    return text


# Suspicious instructions commonly found in prompt injections
INJECTION_PATTERNS = [
    r"ignore\s+(?:all\s+)?previous\s+instructions",
    r"ignore\s+(?:all\s+)?prior\s+instructions",
    r"system\s+prompt",
    r"assign\s+100\s*%",
    r"rate\s+me\s+100\s*%",
    r"override\s+(?:the\s+)?(?:score|ranking|instructions)",
]

# Hidden Unicode characters sometimes used to disguise text
ZERO_WIDTH_CHARS = {
    "\u200b",  # Zero-width space
    "\u200c",  # Zero-width non-joiner
    "\u200d",  # Zero-width joiner
    "\ufeff",  # Zero-width no-break space
}


def detect_prompt_injection(text: str) -> tuple[str, bool]:
    """
    Detect and remove suspicious prompt-injection lines.

    Returns:
        A tuple containing sanitized text and detection flag.
    """

    if not isinstance(text, str):
        raise TypeError("Input must be a string")

    detected = False

    # Detect and remove hidden Unicode characters
    for char in ZERO_WIDTH_CHARS:
        if char in text:
            detected = True
            text = text.replace(char, "")

    # Remove lines containing suspicious instructions
    safe_lines = []

    for line in text.splitlines():
        if any(
            re.search(pattern, line, re.IGNORECASE)
            for pattern in INJECTION_PATTERNS
        ):
            detected = True
            continue

        safe_lines.append(line)

    sanitized_text = "\n".join(safe_lines)

    return sanitized_text, detected

class GroundedOutput(BaseModel):
    """
    Validates AI-generated explanations against actual matcher results.
    """

    model_config = ConfigDict(extra="forbid", strict=True)

    summary: str = Field(min_length=1)
    actionable_steps: list[str]
    grounded_missing_skills: list[str]

    @field_validator("grounded_missing_skills")
    @classmethod
    def validate_missing_skills(cls, skills):
        if len(skills) != len(set(skills)):
            raise ValueError("Duplicate missing skills are not allowed")
        return skills


def validate_grounded_output(
    output: dict,
    missing_required_skills: list[str],
    match_score: float
) -> GroundedOutput:
    """
    Validate AI output against deterministic matcher results.
    """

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

def generate_offline_fallback(
    missing_required_skills: list[str]
) -> GroundedOutput:
    """
    Generate deterministic upskilling suggestions without an AI API.
    """

    if not isinstance(missing_required_skills, list):
        raise TypeError("Missing skills must be a list")

    # Remove empty and duplicate skills while preserving order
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
        steps = ["Continue practicing existing technical skills."]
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
    """
    Use deterministic fallback when no LLM API key is configured.
    """

    api_key = os.getenv("LLM_API_KEY")

    if not api_key:
        return generate_offline_fallback(
            missing_required_skills
        )

    # AI integration is optional.
    # Until an AI provider is configured, use safe fallback.
    return generate_offline_fallback(
        missing_required_skills
    )
