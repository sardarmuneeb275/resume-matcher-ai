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

## Setup (3 steps)

1. Clone the repository and enter it:
   ```bash
   git clone <repo-url>
   cd resume-matcher-ai
   ```
2. Create a virtual environment and install pinned dependencies:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate        # Windows
   # source .venv/bin/activate   # macOS / Linux
   pip install -r requirements.txt
   ```
3. Generate the synthetic dataset:
   ```bash
   python src/matcher/data_gen.py
   ```

## Run the tests

```bash
python -m pytest tests/ -q
```

The tests prove that two runs with `seed=42` produce identical data
and byte-identical output files, and that all required fields exist.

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
├── requirements.txt       # Pinned versions
├── .env.example           # Placeholder config only — no real keys
└── README.md
```

## Configuration

Copy `.env.example` to `.env` for local settings. Never commit real
API keys or secrets — `.env` is listed in `.gitignore`.
