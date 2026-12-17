
from src.matcher.data_gen import generate_dataset


def test_reproducibility():
    # Generate dataset twice using the same seed
    run1 = generate_dataset(seed=42)
    run2 = generate_dataset(seed=42)

    # Both outputs must be identical
    assert run1 == run2


def test_dataset_counts():
    dataset = generate_dataset(seed=42)

    assert len(dataset["candidates"]) == 300
    assert len(dataset["jobs"]) == 60
    assert len(dataset["applications"]) == 1200


def test_application_references():
    dataset = generate_dataset(seed=42)

    candidate_ids = {
        c["candidate_id"] for c in dataset["candidates"]
    }

    job_ids = {
        j["job_id"] for j in dataset["jobs"]
    }

    for application in dataset["applications"]:
        assert application["candidate_id"] in candidate_ids
        assert application["job_id"] in job_ids
