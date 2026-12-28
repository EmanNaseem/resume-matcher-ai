
import json
import random
from pathlib import Path


SEED = 42
rng = random.Random(SEED)

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_FILE = ROOT / "data" / "golden" / "golden_eval.jsonl"


# Required and preferred skills must exist in taxonomy.json.
PROFILES = {
    "AI/ML": {
        "title": "Machine Learning Engineer",
        "required": [
            "python", "machine learning", "scikit-learn",
            "pandas", "numpy"
        ],
        "preferred": [
            "pytorch", "tensorflow", "deep learning", "statistics"
        ],
        "core": ["python", "machine learning"],
        "mismatch": ["excel", "power bi", "tableau", "html", "css"]
    },
    "Backend": {
        "title": "Backend Developer",
        "required": [
            "java", "spring", "sql", "rest api", "docker"
        ],
        "preferred": [
            "mongodb", "redis", "kubernetes", "aws"
        ],
        "core": ["java", "spring"],
        "mismatch": ["python", "pandas", "numpy", "power bi", "tableau"]
    },
    "Frontend": {
        "title": "Frontend Developer",
        "required": [
            "javascript", "typescript", "react", "html", "css"
        ],
        "preferred": [
            "nextjs", "vuejs", "angular", "git"
        ],
        "core": ["javascript", "react"],
        "mismatch": ["java", "spring", "sql", "docker", "mongodb"]
    },
    "Data Science": {
        "title": "Data Scientist",
        "required": [
            "python", "sql", "pandas", "numpy", "statistics"
        ],
        "preferred": [
            "power bi", "tableau", "scikit-learn", "matplotlib"
        ],
        "core": ["python", "pandas"],
        "mismatch": ["html", "css", "react", "angular", "nodejs"]
    }
}


# Label counts per family:
# AI/ML:  6, 9, 7, 8
# Backend: 6, 9, 8, 7
# Frontend: 6, 9, 7, 8
# Data Science: 6, 9, 8, 7

LABEL_COUNTS = {
    "AI/ML": {3: 6, 2: 9, 1: 7, 0: 8},
    "Backend": {3: 6, 2: 9, 1: 8, 0: 7},
    "Frontend": {3: 6, 2: 9, 1: 7, 0: 8},
    "Data Science": {3: 6, 2: 9, 1: 8, 0: 7}
}


def make_resume_skills(profile, label, hard_negative):
    required = profile["required"]

    if label == 3:
        return required.copy()

    if label == 2:
        # 60% required-skill coverage, including core skills.
        remaining = [
            skill for skill in required
            if skill not in profile["core"]
        ]
        return profile["core"] + rng.sample(remaining, 1)

    if label == 1:
        # 40% required-skill coverage.
        remaining = [
            skill for skill in required
            if skill not in profile["core"]
        ]
        return [profile["core"][0]] + rng.sample(remaining, 1)

    # Label 0: incompatible skill stack.
    return profile["mismatch"].copy()


def make_resume_text(skills, seniority, resume_length, role):
    if seniority == "Fresh Graduate":
        introduction = (
            f"Entry-level {role} candidate with academic "
            "projects and practical learning experience."
        )
        evidence = (
            "Completed university assignments and personal projects. "
            "Interested in developing technical skills."
        )
    else:
        introduction = (
            f"Experienced professional working in {role} "
            "with practical industry experience."
        )
        evidence = (
            "Worked on software projects, solved technical problems, "
            "collaborated with teams, and maintained project documentation."
        )

    text = (
        f"{introduction} "
        f"Technical skills include {', '.join(skills)}. "
        f"{evidence}"
    )

    # Keep short resumes below 150 words.
    if resume_length == "Long":
        details = [
            "Contributed to project planning and implementation.",
            "Reviewed technical requirements and documented solutions.",
            "Used structured problem solving to complete assigned tasks.",
            "Collaborated with team members during development.",
            "Tested features and improved project quality.",
            "Maintained clear records of project activities.",
            "Applied programming concepts to practical challenges."
        ]

        index = 0
        while len(text.split()) < 155:
            text += " " + details[index % len(details)]
            index += 1

    return text


def generate_dataset():
    records = []
    candidate_number = 1
    job_number = 1

    families = list(PROFILES.items())

    for family_index, (family, profile) in enumerate(families):

        # Create the required label distribution.
        labels = []

        for label, count in LABEL_COUNTS[family].items():
            labels.extend([label] * count)

        # Exactly six hard negatives per family.
        label_zero_positions = [
            i for i, label in enumerate(labels) if label == 0
        ]

        hard_positions = set(label_zero_positions[:6])

        entries = [
            {
                "label": label,
                "hard_negative": i in hard_positions
            }
            for i, label in enumerate(labels)
        ]

        rng.shuffle(entries)

        # Exactly 10 fresh graduates and 20 experienced candidates.
        seniorities = (
            ["Fresh Graduate"] * 10
            + ["Experienced"] * 20
        )
        rng.shuffle(seniorities)

        # Exactly 15 short and 15 long resumes per family.
        # Five fresh graduates have sparse short resumes.

        fresh_positions = [
            i for i, seniority in enumerate(seniorities)
            if seniority == "Fresh Graduate"
        ]

        sparse_positions = set(fresh_positions[:5])

        # All sparse resumes must also be short.
        short_positions = set(sparse_positions)

        remaining_positions = [
            i for i in range(30) if i not in short_positions]

        short_positions.update(rng.sample(remaining_positions, 10))
        # Three jobs per family, each with ten candidate pairs.
        for group_index in range(3):

            current_job_id = f"JOB{job_number:03d}"
            job_number += 1

            # Seven development jobs and five holdout jobs.
            if family_index < 3:
                split = (
                    "development"
                    if group_index < 2
                    else "holdout"
                )
            else:
                split = (
                    "development"
                    if group_index == 0
                    else "holdout"
                )

            job_text = (
                f"We are hiring a {profile['title']}. "
                f"Required skills: {', '.join(profile['required'])}. "
                f"Preferred skills: {', '.join(profile['preferred'])}. "
                "Candidates should demonstrate relevant technical "
                "knowledge and practical project experience."
            )

            group_entries = entries[
                group_index * 10:(group_index + 1) * 10
            ]

            for local_index, entry in enumerate(group_entries):

                global_index = group_index * 10 + local_index

                label = entry["label"]
                hard_negative = entry["hard_negative"]
                seniority = seniorities[global_index]
                sparse_resume = global_index in sparse_positions

                resume_length = (
                    "Short"
                    if global_index in short_positions
                    else "Long"
                )

                skills = make_resume_skills(
                    profile, label, hard_negative
                )

                resume_text = make_resume_text(
                    skills,
                    seniority,
                    resume_length,
                    profile["title"]
                )

                candidate_id = f"CAND{candidate_number:03d}"
                candidate_number += 1

                if seniority == "Fresh Graduate":
                    experience = 0.0
                    required_experience = 0.0
                else:
                    experience = float(rng.randint(2, 8))
                    required_experience = 2.0

                record = {
                    "pair_id": f"PAIR{candidate_number - 1:03d}",
                    "candidate_id": candidate_id,
                    "job_id": current_job_id,
                    "role_family": family,
                    "seniority": seniority,
                    "resume_length": resume_length,
                    "resume_word_count": len(resume_text.split()),
                    "sparse_resume": sparse_resume,
                    "resume_skills": sorted(skills),
                    "resume_text": resume_text,
                    "job_required_skills": profile["required"],
                    "job_preferred_skills": profile["preferred"],
                    "job_text": job_text,
                    "candidate_experience_years": experience,
                    "required_experience_years": required_experience,
                    "relevance_label": label,
                    "hard_negative": hard_negative,
                    "split": split
                }

                records.append(record)

    records.sort(key=lambda item: item["pair_id"])

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )

    print(f"Dataset created: {OUTPUT_FILE}")
    print(f"Total pairs: {len(records)}")

    print("\nLabel distribution:")
    for label in [3, 2, 1, 0]:
        count = sum(
            r["relevance_label"] == label for r in records
        )
        print(f"Label {label}: {count}")

    print("\nRole family distribution:")
    for family in PROFILES:
        count = sum(
            r["role_family"] == family for r in records
        )
        print(f"{family}: {count}")

    print("\nSplit distribution:")
    for split in ["development", "holdout"]:
        count = sum(r["split"] == split for r in records)
        print(f"{split}: {count}")

    print(
        "\nHard negatives:",
        sum(r["hard_negative"] for r in records)
    )


if __name__ == "__main__":
    generate_dataset()
