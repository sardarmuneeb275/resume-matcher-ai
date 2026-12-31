"""Tests for the frozen Golden Evaluation Set (Week 2, Task 3)."""

import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "data" / "golden_eval" / "golden_pairs.jsonl"
CHECKSUM = ROOT / "data" / "golden_eval" / "golden_pairs.jsonl.sha256"
SPEC = ROOT / "docs" / "GOLDEN_EVAL_SET.md"


def load_pairs() -> list[dict]:
    return [json.loads(line) for line in GOLDEN.read_text().splitlines()]


def test_pair_count_in_range():
    assert 100 <= len(load_pairs()) <= 150


def test_four_role_families_balanced():
    families = Counter(p["role_family"] for p in load_pairs())
    assert set(families) == {"ai-ml", "backend", "frontend", "data"}
    assert all(count == 30 for count in families.values())


def test_labels_are_0_to_3_and_all_present():
    labels = Counter(p["label"] for p in load_pairs())
    assert set(labels) == {0, 1, 2, 3}


def test_at_least_20_percent_hard_negatives():
    pairs = load_pairs()
    hard = sum(p["hard_negative"] for p in pairs)
    assert hard / len(pairs) >= 0.20
    assert all(p["label"] == 0 for p in pairs if p["hard_negative"])


def test_sparse_fresh_grads_present():
    pairs = load_pairs()
    sparse = [p for p in pairs if p["sparse_fresh_grad"]]
    assert len(sparse) >= 20
    assert all(p["candidate"]["years_exp"] == 0 for p in sparse)


def test_pair_ids_unique():
    ids = [p["pair_id"] for p in load_pairs()]
    assert len(ids) == len(set(ids))


def test_checksum_matches_frozen_file():
    digest = hashlib.sha256(GOLDEN.read_bytes()).hexdigest()
    recorded = CHECKSUM.read_text().split()[0]
    assert digest == recorded
    assert digest in SPEC.read_text(encoding="utf-8")
