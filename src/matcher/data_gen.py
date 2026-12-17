
import json
import random
from datetime import date, timedelta
from pathlib import Path


# Project configuration
TOTAL_CANDIDATES = 300
TOTAL_JOBS = 60
TOTAL_APPLICATIONS = 1200

START_DATE = date(2026, 1, 1)
END_DATE = date(2026, 6, 30)

CITIES = [
    "Karachi", "Lahore", "Islamabad", "Rawalpindi",
    "Faisalabad", "Multan", "Peshawar", "Quetta"
]

SKILLS = [
    "Python", "Java", "SQL", "Machine Learning",
    "Data Analysis", "Power BI", "Excel", "JavaScript",
    "Node.js", "React", "HTML", "CSS", "C++",
    "Deep Learning", "Statistics", "Communication"
]

# Different skill spellings to create realistic messy data
SKILL_VARIANTS = {
    "Python": ["Python", "python", " PYTHON ", "Python Programming"],
    "Java": ["Java", "JAVA", "java"],
    "SQL": ["SQL", "sql", "Structured Query Language"],
    "Node.js": ["Node.js", "NodeJS", "node js"],
    "Machine Learning": ["Machine Learning", "machine learning", "ML"],
    "Data Analysis": ["Data Analysis", "data analysis", "Data Analytics"]
}

JOB_TITLES = [
    "Python Developer",
    "Data Analyst",
    "Machine Learning Engineer",
    "Java Developer",
    "Frontend Developer",
    "Data Scientist",
    "Software Engineer",
    "AI Engineer",
    "Business Analyst",
    "Backend Developer"
]


def random_date(rng):
    """Generate a random date within six months."""
    days = (END_DATE - START_DATE).days
    return START_DATE + timedelta(days=rng.randint(0, days))


def messy_skill(skill, rng):
    """Return a skill in different formats."""
    variants = SKILL_VARIANTS.get(skill, [skill])
    return rng.choice(variants)


def generate_dataset(seed=42):
    """
    Generate reproducible synthetic candidates,
    jobs and application outcomes.
    """

    rng = random.Random(seed)

    # 1. Generate candidates
    candidates = []

    for i in range(1, TOTAL_CANDIDATES + 1):
        years_exp = rng.choices(
            [0, 1, 2, 3, 4, 5, 7, 10],
            weights=[30, 20, 15, 12, 8, 7, 5, 3]
        )[0]

        selected_skills = rng.sample(
            SKILLS,
            k=rng.randint(2, 6)
        )

        raw_skills = [
            messy_skill(skill, rng)
            for skill in selected_skills
        ]

        resume_text = (
            f"Candidate with {years_exp} years of experience. "
            f"Skills include: {', '.join(raw_skills)}. "
            f"Interested in professional growth and teamwork."
        )

        candidates.append({
            "candidate_id": f"C{i:03d}",
            "city": rng.choice(CITIES),
            "years_exp": years_exp,
            "raw_skills": raw_skills,
            "resume_text": resume_text
        })

    # 2. Generate job postings
    jobs = []

    for i in range(1, TOTAL_JOBS + 1):
        selected_skills = rng.sample(
            SKILLS,
            k=rng.randint(3, 6)
        )

        required_skills = selected_skills[:3]
        preferred_skills = selected_skills[3:]

        jobs.append({
            "job_id": f"J{i:03d}",
            "title": rng.choice(JOB_TITLES),
            "required_skills": [
                messy_skill(skill, rng)
                for skill in required_skills
            ],
            "preferred_skills": [
                messy_skill(skill, rng)
                for skill in preferred_skills
            ],
            "created_at": random_date(rng).isoformat()
        })

    # 3. Generate application outcomes
    applications = []

    all_pairs = [
        (candidate["candidate_id"], job["job_id"])
        for candidate in candidates
        for job in jobs
    ]

    selected_pairs = rng.sample(
        all_pairs,
        TOTAL_APPLICATIONS
    )

    for i, (candidate_id, job_id) in enumerate(selected_pairs, 1):

        applications.append({
            "application_id": f"A{i:04d}",
            "candidate_id": candidate_id,
            "job_id": job_id,
            "applied_at": random_date(rng).isoformat(),
            "shortlisted": rng.choice([0, 1])
        })

    return {
        "candidates": candidates,
        "jobs": jobs,
        "applications": applications
    }


def save_dataset(dataset):
    """Save datasets as JSONL files."""

    project_root = Path(__file__).resolve().parents[2]
    output_dir = project_root / "data" / "synthetic"

    output_dir.mkdir(parents=True, exist_ok=True)

    for name, records in dataset.items():
        file_path = output_dir / f"{name}.jsonl"

        with file_path.open("w", encoding="utf-8", newline="\n") as file:
            for record in records:
                file.write(
                    json.dumps(record, sort_keys=True) + "\n"
                )

    print("Datasets saved successfully!")


if __name__ == "__main__":
    dataset = generate_dataset(seed=42)

    save_dataset(dataset)

    print("Candidates:", len(dataset["candidates"]))
    print("Jobs:", len(dataset["jobs"]))
    print("Applications:", len(dataset["applications"]))
