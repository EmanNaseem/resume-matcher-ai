
# Resume Matcher AI

A Python-based AI project designed to explore
resume and job matching using synthetic data.

## Project Overview

This project generates realistic synthetic datasets
for candidates, job postings, and application outcomes.

## Dataset Information

| Dataset | Records |
|---|---:|
| Candidates | 300 |
| Job Postings | 60 |
| Application Outcomes | 1,200 |

## Features

- Reproducible synthetic data generation
- Fixed random seed (42)
- Realistic skill variations and messy data
- JSONL dataset storage
- Automated unit testing

## Project Structure

```text
resume-matcher-ai/
├── src/matcher/
├── tests/
├── data/synthetic/
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Setup Instructions

### 1. Clone Repository

```bash
git clone YOUR_REPOSITORY_URL
cd resume-matcher-ai
```

### 2. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Generate Synthetic Data

```bash
python -m src.matcher.data_gen
```

### 4. Run Tests

```bash
python -m pytest -v
```

## Reproducibility

The generator uses a fixed random seed of 42.
Repeated runs with the same seed produce identical
synthetic datasets.

## License

For educational purposes.
## Validation and Testing

The project includes automated tests to verify the reliability of synthetic data generation.

### Test Coverage
- **Reproducibility:** Confirms that two runs with seed 42 generate identical outputs.
- **Dataset Counts:** Verifies the expected number of candidates, jobs, and application outcomes.
- **Application References:** Checks that generated application records reference valid candidates and job postings.

### Run Tests

```bash
python -m pytest -v
```

All tests should pass before submitting changes.

### Expected Dataset Counts
- Candidates: 300
- Job Postings: 60
- Application Outcomes: 1,200