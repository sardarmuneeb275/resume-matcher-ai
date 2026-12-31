# Resume Matcher AI

Applied AI & Machine Learning virtual internship project (Placement.pk).
The goal is to match candidate resumes to job postings using a clean,
reproducible Python ML codebase — no paid API keys required.

## Week 1: Project Setup & Synthetic Data

This week sets up the repository structure and a seeded synthetic data
generator. Running the generator twice with the same seed produces
byte-identical datasets, which the tests prove.

Generated data (`data/synthetic/`):
- `candidates.jsonl` — 300 synthetic candidates
- `jobs.jsonl` — 60 job postings
- `outcomes.jsonl` — 1,200 application outcomes over 6 months

The data intentionally includes realistic messiness: mixed casing
("Python" vs "python "), skill aliases ("Node.js" vs "NodeJS"), and
sparse fresh-graduate profiles.

## Setup (single-command onboarding)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m matcher.data_gen --seed 42 --out data/synthetic
pytest -v
```

On Windows, activate the environment with `.venv\Scripts\activate`
instead of the `source` command. Everything else is identical.

The generator writes `candidates.jsonl` (300), `jobs.jsonl` (60) and
`outcomes.jsonl` (1,200) into `data/synthetic/`. Two runs with
`seed=42` produce byte-identical files; the tests verify this with
SHA-256 checksums.

## Repository layout

```
resume-matcher-ai/
├── src/matcher/
│   ├── __init__.py
│   ├── data_gen.py        # Seeded synthetic candidates, jobs & outcomes
│   ├── taxonomy/          # Week 2 skill normalizer
│   ├── ranking/           # Week 3 hybrid matcher
│   ├── safety/            # Week 4 fairness & prompt guardrails
│   └── api/               # Week 3 FastAPI routes
├── tests/
│   └── test_data_gen.py   # Proves two runs with seed=42 match identically
├── data/synthetic/        # Generated JSONL files
├── requirements.txt       # Pinned exact versions
├── pytest.ini             # pythonpath = src
├── .env.example           # Placeholder config only — no real keys
└── README.md
```

## Configuration

Copy `.env.example` to `.env` for local settings. Never commit real
API keys or secrets — `.env` is listed in `.gitignore`.

## Week 2: Skill Taxonomy & Normalizer

`data/taxonomy.json` maps 129 aliases to 72 canonical skills across
ML/Data, Backend, Frontend and DevOps/Cloud.
`src/matcher/taxonomy/normalizer.py` exposes
`extract_skills(text) -> {"canonical_skills": [...], "matched_aliases": [...]}`
(unique, sorted). Safe token lookarounds make punctuation skills
(C++, C#, .NET, Node.js) match cleanly while "Go" never matches
"Google" and "R" never matches "React". Covered by
`tests/test_normalizer.py` (20 tests); run `pytest -v`.

## Week 2: Golden Evaluation Set

`docs/GOLDEN_EVAL_SET.md` specifies the frozen 120-pair golden set
(4 role families, 0–3 rubric, 25% hard negatives, 20% sparse
fresh-grads) in `eval/golden_v1.jsonl`, split into dev (70) and
locked holdout (50), generated
deterministically by `tools/generate_golden_set.py` and pinned by
SHA-256 checksum. It is a holdout yardstick: never tune on it.
