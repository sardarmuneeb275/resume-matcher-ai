"""Generate the frozen Golden Evaluation Set (Week 2, Task 3).

Deterministic: running this script always produces byte-identical
data/golden_eval/golden_pairs.jsonl. The SHA-256 of that file is
recorded in docs/GOLDEN_EVAL_SET.md and golden_pairs.jsonl.sha256;
any change to the set requires a version bump there.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "golden_eval" / "golden_pairs.jsonl"

# Per role family: job title, required skills, and candidate skill
# profiles for each relevance label. Label 0 profiles split into
# hard negatives (similar title, wrong core stack) and easy negatives.
FAMILIES = {
    "backend": {
        "title": "Junior Python/FastAPI Developer",
        "required": ["python", "fastapi", "sql", "postgresql"],
        "3": ["python", "fastapi", "sql", "postgresql", "docker", "git"],
        "2": ["python", "flask", "sql", "mysql", "git"],
        "1": ["python", "pandas", "numpy", "excel"],
        "hard0": ["java", "spring-boot", "sql", "mysql"],
        "easy0": ["html", "css", "javascript"],
    },
    "ai-ml": {
        "title": "Junior Machine Learning Engineer",
        "required": ["python", "scikit-learn", "pandas", "sql"],
        "3": ["python", "scikit-learn", "pandas", "numpy", "sql", "git"],
        "2": ["python", "pandas", "numpy", "statistics", "excel"],
        "1": ["python", "sql", "excel", "power-bi"],
        "hard0": ["javascript", "react", "html", "css"],
        "easy0": ["php", "laravel", "mysql"],
    },
    "frontend": {
        "title": "Junior Frontend Developer (React)",
        "required": ["javascript", "react", "html", "css"],
        "3": ["javascript", "typescript", "react", "html", "css", "git"],
        "2": ["javascript", "vue", "html", "css", "git"],
        "1": ["html", "css", "javascript"],
        "hard0": ["python", "django", "postgresql", "docker"],
        "easy0": ["java", "spring-boot", "mysql"],
    },
    "data": {
        "title": "Junior Data Analyst",
        "required": ["sql", "python", "pandas", "power-bi"],
        "3": ["sql", "python", "pandas", "power-bi", "excel"],
        "2": ["sql", "excel", "tableau", "statistics"],
        "1": ["excel", "power-bi"],
        "hard0": ["javascript", "nodejs", "mongodb", "express"],
        "easy0": ["cpp", "linux", "git"],
    },
}

# 30 pairs per family x 4 families = 120 pairs.
# Label mix per family: 3->7, 2->8, 1->7, 0->8 (6 hard + 2 easy),
# so hard negatives are 24/120 = 20% of the set.
PLAN = [("3", 7), ("2", 8), ("1", 7), ("hard0", 6), ("easy0", 2)]
CITIES = ["Lahore", "Karachi", "Islamabad", "Peshawar", "Multan"]


def build_pairs() -> list[dict]:
    pairs: list[dict] = []
    counter = 0
    for family, spec in FAMILIES.items():
        for tier, count in PLAN:
            label = 0 if tier.endswith("0") else int(tier)
            for i in range(count):
                counter += 1
                skills = spec[tier]
                # Every 5th candidate is a sparse fresh graduate:
                # 0 years experience and only the first 2 skills listed.
                sparse = counter % 5 == 0
                shown_skills = skills[:2] if sparse else skills
                years_exp = 0 if sparse else (i % 4)
                pairs.append(
                    {
                        "pair_id": f"gold-{counter:03d}",
                        "role_family": family,
                        "job": {
                            "title": spec["title"],
                            "required_skills": spec["required"],
                        },
                        "candidate": {
                            "city": CITIES[counter % len(CITIES)],
                            "years_exp": years_exp,
                            "skills": shown_skills,
                            "resume_text": (
                                f"{years_exp} years experience. Skills: "
                                + ", ".join(shown_skills)
                                + "."
                            ),
                        },
                        "label": label,
                        "hard_negative": tier == "hard0",
                        "sparse_fresh_grad": sparse,
                    }
                )
    return pairs


def main() -> None:
    pairs = build_pairs()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    text = "".join(json.dumps(p, sort_keys=True) + "\n" for p in pairs)
    OUT.write_text(text, encoding="utf-8")
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    (OUT.parent / "golden_pairs.jsonl.sha256").write_text(
        f"{digest}  golden_pairs.jsonl\n", encoding="utf-8"
    )
    print(f"{len(pairs)} pairs written, sha256={digest}")


if __name__ == "__main__":
    main()
