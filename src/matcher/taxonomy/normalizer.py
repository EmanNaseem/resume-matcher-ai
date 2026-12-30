
import json
import re
from functools import lru_cache
from pathlib import Path
from typing import TypedDict


class SkillExtractionResult(TypedDict):
    canonical_skills: list[str]
    matched_aliases: list[str]

@lru_cache(maxsize=1)
def load_taxonomy() -> dict[str, list[str]]:
    """Load the skill taxonomy from the project data directory."""
    project_root = Path(__file__).resolve().parents[3]
    taxonomy_path = project_root / "data" / "taxonomy.json"

    with taxonomy_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def extract_skills(text: str) -> SkillExtractionResult:
    """
    Extract unique canonical skills and matched aliases
    from the provided resume or job description text.
    """
    if not isinstance(text, str):
        raise TypeError("Input text must be a string.")

    if not text.strip():
        return {
            "canonical_skills": [],
            "matched_aliases": []
        }

    taxonomy = load_taxonomy()

    canonical_skills = set()
    matched_aliases = set()

    # Sort aliases by length to check longer phrases first.
    for canonical, aliases in taxonomy.items():
        for alias in sorted(aliases, key=len, reverse=True):

            # Escape special regex characters such as +, # and .
            escaped_alias = re.escape(alias)

            # Prevent partial matches inside other words or skills.
            pattern = (
                r"(?<![A-Za-z0-9_+#.])"
                + escaped_alias
                + r"(?![A-Za-z0-9_+#.])"
            )

            matches = re.finditer(pattern, text, flags=re.IGNORECASE)

            for match in matches:
                canonical_skills.add(canonical)
                matched_aliases.add(match.group(0))

    return {
        "canonical_skills": sorted(canonical_skills),
        "matched_aliases": sorted(matched_aliases)
    }
