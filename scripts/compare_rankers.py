
import json
import re
import math
import sys
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from matcher.ranking.hybrid_matcher import calculate_match


DATASET_FILE = ROOT / "data" / "golden" / "golden_eval.jsonl"


def load_dataset():
    with DATASET_FILE.open("r", encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def keyword_overlap_score(resume_text, job_text):
    """Simple pure keyword-overlap baseline."""
    resume_words = set(re.findall(r"\b[a-zA-Z0-9+#.]+\b", resume_text.lower()))
    job_words = set(re.findall(r"\b[a-zA-Z0-9+#.]+\b", job_text.lower()))

    if not job_words:
        return 0.0

    return len(resume_words & job_words) / len(job_words) * 100


def precision_at_5(ranked_records):
    """Relevant means relevance label >= 2."""
    top_5 = ranked_records[:5]

    if not top_5:
        return 0.0

    relevant = sum(
        record["relevance_label"] >= 2
        for record in top_5
    )

    return relevant / 5


def dcg_at_10(ranked_records):
    score = 0.0

    for rank, record in enumerate(ranked_records[:10], start=1):
        relevance = record["relevance_label"]
        gain = (2 ** relevance) - 1
        score += gain / math.log2(rank + 1)

    return score


def ndcg_at_10(ranked_records):
    actual_dcg = dcg_at_10(ranked_records)

    ideal_records = sorted(
        ranked_records,
        key=lambda record: record["relevance_label"],
        reverse=True
    )

    ideal_dcg = dcg_at_10(ideal_records)

    if ideal_dcg == 0:
        return 0.0

    return actual_dcg / ideal_dcg


def evaluate_ranker(groups, score_key):
    precision_scores = []
    ndcg_scores = []

    for job_id, records in groups.items():
        ranked = sorted(
            records,
            key=lambda record: record[score_key],
            reverse=True
        )

        precision_scores.append(precision_at_5(ranked))
        ndcg_scores.append(ndcg_at_10(ranked))

    return {
        "Precision@5": sum(precision_scores) / len(precision_scores),
        "NDCG@10": sum(ndcg_scores) / len(ndcg_scores)
    }


def main():
    records = load_dataset()

    # Use the development split for evaluation.
    records = [
        record for record in records
        if record["split"] == "holdout"
    ]

    groups = defaultdict(list)

    for record in records:
        # Baseline score
        record["baseline_score"] = keyword_overlap_score(
            record["resume_text"],
            record["job_text"]
        )

        # Hybrid score
        hybrid_result = calculate_match(
            resume_text=record["resume_text"],
            job_text=record["job_text"],
            required_skills=record["job_required_skills"],
            preferred_skills=record["job_preferred_skills"],
            candidate_experience_years=record["candidate_experience_years"],
            required_experience_years=record["required_experience_years"]
        )

        record["hybrid_score"] = hybrid_result["final_score"]

        groups[record["job_id"]].append(record)

    baseline_results = evaluate_ranker(
        groups, "baseline_score"
    )

    hybrid_results = evaluate_ranker(
        groups, "hybrid_score"
    )

    print("\n===== BASELINE VS HYBRID COMPARISON =====")
    print("Evaluation records:", len(records))
    print("Evaluation jobs:", len(groups))
    print("Relevance threshold: label >= 2")

    print("\nMetric             Baseline       Hybrid")
    print("-----------------------------------------")

    for metric in ["Precision@5", "NDCG@10"]:
        baseline = baseline_results[metric]
        hybrid = hybrid_results[metric]

        print(
            f"{metric:<18} "
            f"{baseline:.4f}         {hybrid:.4f}"
        )

    print("\n===== COMPARISON COMPLETE =====")


if __name__ == "__main__":
    main()
