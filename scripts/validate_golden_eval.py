
import json
import sys
from pathlib import Path
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parents[1]

DATASET_FILE = ROOT / "data" / "golden" / "golden_eval.jsonl"
TAXONOMY_FILE = ROOT / "data" / "taxonomy.json"


def validate_dataset():
    errors = []

    with DATASET_FILE.open("r", encoding="utf-8") as file:
        records = [json.loads(line) for line in file if line.strip()]

    with TAXONOMY_FILE.open("r", encoding="utf-8") as file:
        taxonomy = json.load(file)

    valid_skills = set(taxonomy.keys())

    # 1. Total records and unique IDs
    if len(records) != 120:
        errors.append(f"Expected 120 records, found {len(records)}.")

    pair_ids = [r["pair_id"] for r in records]
    candidate_ids = [r["candidate_id"] for r in records]

    if len(pair_ids) != len(set(pair_ids)):
        errors.append("Duplicate pair IDs found.")

    if len(candidate_ids) != len(set(candidate_ids)):
        errors.append("Duplicate candidate IDs found.")

    # 2. Label distribution
    label_counts = Counter(r["relevance_label"] for r in records)
    expected_labels = {3: 24, 2: 36, 1: 30, 0: 30}

    if dict(label_counts) != expected_labels:
        errors.append(f"Incorrect label distribution: {dict(label_counts)}")

    # 3. Role family distribution
    family_counts = Counter(r["role_family"] for r in records)

    if len(family_counts) != 4 or any(
        count != 30 for count in family_counts.values()
    ):
        errors.append("Role family distribution is incorrect.")

    # 4. Development and holdout split
    split_counts = Counter(r["split"] for r in records)

    if split_counts != {"development": 70, "holdout": 50}:
        errors.append(f"Incorrect split distribution: {dict(split_counts)}")

    # Ensure the same job does not appear in both splits
    job_splits = defaultdict(set)

    for record in records:
        job_splits[record["job_id"]].add(record["split"])

    if any(len(splits) > 1 for splits in job_splits.values()):
        errors.append("A job ID appears in multiple splits.")

    # 5. Hard negatives
    hard_negatives = [r for r in records if r["hard_negative"]]

    if len(hard_negatives) != 24:
        errors.append(f"Expected 24 hard negatives, found {len(hard_negatives)}.")

    if any(r["relevance_label"] != 0 for r in hard_negatives):
        errors.append("A hard negative has a relevance label other than 0.")

    # 6. Seniority distribution
    seniority_counts = Counter(r["seniority"] for r in records)

    if seniority_counts != {
        "Fresh Graduate": 40,
        "Experienced": 80
    }:
        errors.append(f"Incorrect seniority distribution: {dict(seniority_counts)}")

    # 7. Resume length and sparse resumes
    short_count = 0
    long_count = 0
    sparse_count = 0
    sparse_fresh_count = 0

    for record in records:
        actual_words = len(record["resume_text"].split())

        if record["resume_word_count"] != actual_words:
            errors.append(
                f"{record['pair_id']}: incorrect resume word count."
            )

        if record["resume_length"] == "Short":
            short_count += 1
            if actual_words >= 150:
                errors.append(
                    f"{record['pair_id']}: short resume has 150+ words."
                )

        elif record["resume_length"] == "Long":
            long_count += 1
            if actual_words < 150:
                errors.append(
                    f"{record['pair_id']}: long resume has fewer than 150 words."
                )

        else:
            errors.append(
                f"{record['pair_id']}: invalid resume length category."
            )

        if record["sparse_resume"]:
            sparse_count += 1

            if record["resume_length"] != "Short":
                errors.append(
                    f"{record['pair_id']}: sparse resume is not short."
                )

            if record["seniority"] == "Fresh Graduate":
                sparse_fresh_count += 1
            else:
                errors.append(
                    f"{record['pair_id']}: sparse resume is not a fresh graduate."
                )

    if short_count != 60 or long_count != 60:
        errors.append("Expected 60 short and 60 long resumes.")

    if sparse_count < 20 or sparse_fresh_count < 20:
        errors.append("Sparse fresh-graduate resume requirement not met.")

    # 8. Skill taxonomy validation
    for record in records:
        all_skills = (
            record["resume_skills"]
            + record["job_required_skills"]
            + record["job_preferred_skills"]
        )

        invalid_skills = set(all_skills) - valid_skills

        if invalid_skills:
            errors.append(
                f"{record['pair_id']}: invalid skills {sorted(invalid_skills)}"
            )

    # 9. Relevance label and required-skill coverage
    for record in records:
        required = set(record["job_required_skills"])
        resume = set(record["resume_skills"])

        coverage = (
            len(required & resume) / len(required)
            if required else 0
        )

        label = record["relevance_label"]

        if label == 3 and coverage < 0.80:
            errors.append(f"{record['pair_id']}: label 3 coverage too low.")

        elif label == 2 and not (0.60 <= coverage < 0.80):
            errors.append(f"{record['pair_id']}: label 2 coverage invalid.")

        elif label == 1 and not (0.25 <= coverage < 0.60):
            errors.append(f"{record['pair_id']}: label 1 coverage invalid.")

        elif label == 0 and coverage >= 0.25:
            errors.append(f"{record['pair_id']}: label 0 coverage too high.")

    # 10. Display results
    print("\n===== GOLDEN DATASET VALIDATION =====")
    print("Total records:", len(records))
    print("Label distribution:", dict(label_counts))
    print("Role families:", dict(family_counts))
    print("Splits:", dict(split_counts))
    print("Hard negatives:", len(hard_negatives))
    print("Short resumes:", short_count)
    print("Long resumes:", long_count)
    print("Sparse resumes:", sparse_count)
    print("Sparse fresh graduates:", sparse_fresh_count)

    if errors:
        print("\nVALIDATION FAILED")
        for error in errors:
            print("-", error)
        return False

    print("\nALL VALIDATION CHECKS PASSED!")
    return True


if __name__ == "__main__":
    success = validate_dataset()
    sys.exit(0 if success else 1)
