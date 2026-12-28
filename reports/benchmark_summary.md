
# Hybrid Ranking System – Benchmark Report

## 1. Overview

This report compares a keyword-overlap baseline with the Hybrid Resume Matching System using the Golden Evaluation Set containing 120 synthetic resume-job pairs.

The Hybrid Matcher combines mandatory skill coverage, preferred skill coverage, TF-IDF cosine similarity, and experience alignment.

## 2. Scoring Configuration

| Component | Weight |
|---|---:|
| Mandatory Skill Coverage | 55% |
| Preferred Skill Coverage | 20% |
| TF-IDF Cosine Similarity | 15% |
| Experience Alignment | 10% |

A score cap is applied when mandatory skill coverage falls below 50%.

## 3. Evaluation Methodology

- Dataset: 120 synthetic resume-job pairs.
- Development set: 70 records across 7 jobs.
- Holdout set: 50 records across 5 jobs.
- Baseline: Keyword-overlap scoring.
- Hybrid: Weighted skill coverage, TF-IDF similarity, and experience alignment.
- Relevance threshold for Precision@5: Labels 2 and 3.
- Evaluation metrics: Precision@5 and NDCG@10.

Candidates were ranked separately within each job group.

## 4. Development Results

| Metric | Keyword Baseline | Hybrid Matcher |
|---|---:|---:|
| Precision@5 | 0.7714 | 0.8286 |
| NDCG@10 | 0.9810 | 0.9986 |

## 5. Holdout Results

| Metric | Keyword Baseline | Hybrid Matcher |
|---|---:|---:|
| Precision@5 | 0.8800 | 0.9600 |
| NDCG@10 | 0.9893 | 1.0000 |

## 6. Key Findings

- The Hybrid Matcher outperformed the keyword baseline on both evaluation sets.
- Development Precision@5 improved from 0.7714 to 0.8286.
- Holdout Precision@5 improved from 0.8800 to 0.9600.
- Holdout NDCG@10 reached 1.0000.
- The hybrid approach provides explainable skill matches, missing skills, and weighted component contributions.

## 7. Limitations

- The evaluation uses synthetic data rather than real-world recruitment data.
- The holdout set contains only five job groups.
- High NDCG values may reflect patterns in the synthetic dataset and should not be interpreted as guaranteed real-world performance.
- Further testing on diverse real-world datasets is necessary.

## 8. Conclusion

The Hybrid Matcher achieved better ranking metrics than the keyword-overlap baseline on both development and holdout datasets.

The results support the use of a hybrid ranking approach for explainable resume-job matching, while further real-world evaluation remains necessary.
