"""Tests proving the synthetic data generator is reproducible."""

import hashlib
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.matcher.data_gen import generate_all, write_jsonl


def _hash_rows(rows, tmp_path, name):
    path = tmp_path / name
    write_jsonl(rows, str(path))
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_same_seed_produces_identical_data(tmp_path):
    candidates_1, jobs_1, outcomes_1 = generate_all(seed=42)
    candidates_2, jobs_2, outcomes_2 = generate_all(seed=42)

    assert candidates_1 == candidates_2
    assert jobs_1 == jobs_2
    assert outcomes_1 == outcomes_2

    # Byte-identical files, not just equal objects.
    assert _hash_rows(candidates_1, tmp_path, "c1.jsonl") == \
        _hash_rows(candidates_2, tmp_path, "c2.jsonl")
    assert _hash_rows(jobs_1, tmp_path, "j1.jsonl") == \
        _hash_rows(jobs_2, tmp_path, "j2.jsonl")
    assert _hash_rows(outcomes_1, tmp_path, "o1.jsonl") == \
        _hash_rows(outcomes_2, tmp_path, "o2.jsonl")


def test_dataset_sizes():
    candidates, jobs, outcomes = generate_all(seed=42)
    assert len(candidates) == 300
    assert len(jobs) == 60
    assert len(outcomes) == 1200


def test_required_fields_exist():
    candidates, jobs, outcomes = generate_all(seed=42)
    for c in candidates:
        assert {"candidate_id", "city", "years_exp",
                "raw_skills", "resume_text"} <= set(c)
    for j in jobs:
        assert {"job_id", "title", "required_skills",
                "preferred_skills", "created_at"} <= set(j)
    for o in outcomes:
        assert {"candidate_id", "job_id", "applied_at",
                "shortlisted"} <= set(o)
        assert o["shortlisted"] in (0, 1)
