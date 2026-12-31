# Golden Evaluation Set — Structured Spec (Week 2, Task 3)

Version: **v1.0 (frozen)**
File: `eval/golden_v1.jsonl` (120 candidate–job pairs)
SHA-256: `e475e0e75d7a7dcc3cd518afdfa8f6c5b8d3898f3056b908a4339b063babc19d`
Splits: `eval/dev_eval.jsonl` (70 pairs, tuning allowed) and
`eval/holdout_eval.jsonl` (50 locked pairs, SHA-256
`c1f968e7d9a0077ab2b0acf5ee58591c6fb8833f908d4b8a02c5c247ef465541`,
touched only at Week 5/6 release).
Generator: `tools/generate_golden_set.py` (deterministic; re-running it
reproduces the file byte-for-byte and rewrites
`eval/golden_v1.jsonl.sha256`).

Purpose: prove the Week 3 hybrid ranker beats plain keyword search.
Every experiment is scored on this exact frozen yardstick, so score
changes mean the ranker changed — never the test.

## 1. Four-tier labeling rubric (0–3)

Labels are assigned against the job's **required (mandatory) skills**
only. Preferred skills never raise a label by themselves.

| Label | Meaning | Boundary rule |
|---|---|---|
| 3 | Ideal shortlist | Matches **≥ 80%** of mandatory skills **and** is within 1 year of the job's minimum experience band. Reviewer would shortlist today. |
| 2 | Strong match | Missing only **1–2 mandatory skills**, and only when a transferable adjacent framework is present (e.g. Flask → FastAPI). |
| 1 | Adjacent / stretch | Shares the core language or domain but **< half** the required skills and no proof of the job's main work (e.g. Python data analysis for a backend API role). |
| 0 | Hard negative / mismatch | Missing **≥ 75%** of mandatory skills is **always 0**, even if the title matches or keywords sound similar (e.g. "Software Engineer" with an incompatible stack, 0/4 required skills). |

Tie-breakers so two reviewers agree ≥ 85% of the time:

- Count only skills the candidate **claims with evidence** (project,
  job, or listed skill). A skill mentioned once in a course list with
  no use counts as absent.
- Aliases are normalized first with the Week 2 taxonomy
  (`sklearn` = `scikit-learn`), so spelling never changes a label.
- Experience never overrides stack: 5 years in the wrong stack is
  still label 0; a fresh graduate with the full stack is label 3.
- If torn between two labels, pick the **lower** one and note why;
  conservative labels make ranker improvements harder to fake.
- Process: two reviewers label independently, disagreements are
  discussed against the rules above, and the agreed label plus a
  one-line rationale is frozen. Target inter-reviewer agreement
  ≥ 85% before adjudication; below that, the rubric — not the
  reviewers — gets fixed first.

Worked example (Junior Python/FastAPI role, required: Python,
FastAPI, SQL, PostgreSQL):

- 3 — Python, FastAPI, SQL, PostgreSQL, Docker + deployed REST API.
- 2 — Python, Flask, SQL, MySQL (missing FastAPI, easy ramp-up).
- 1 — Python, Pandas, NumPy, Excel (data analysis, zero backend).
- 0 — Java, Spring Boot, SQL, MySQL (backend title, wrong stack).

## 2. Dataset composition

120 synthetic pairs, 30 per role family, inside the 100–150 target:

| Role family | Example job | Pairs |
|---|---|---|
| AI/ML | Junior Machine Learning Engineer | 30 |
| Backend | Junior Python/FastAPI Developer | 30 |
| Frontend | Junior Frontend Developer (React) | 30 |
| Data | Junior Data Analyst | 30 |

Label mix: 20% Ideal (3 → 24), 30% Strong (2 → 36), 25% Adjacent (1 → 30), 25% Hard Negative (0 → 30).

- **Hard negatives: 30/120 = 25%** (every label-0 pair). Similar
  job title, wrong core stack (e.g. Django/PostgreSQL candidate
  for a React role). These are the pairs keyword search fails on,
  so they carry the signal.
- **Sparse fresh-grad resumes: 24/120 = 20%.** 0 years experience,
  only 2 skills listed, short resume text. The ranker must not bury
  them purely for being short.
- Candidates span Lahore, Karachi, Islamabad, Peshawar and Multan;
  city is never a labeling input (fairness proxy exclusion from the
  Week 1 RFC).
- Each record carries `pair_id`, `role_family`, job title +
  required skills, candidate city/years/skills/resume text, `label`,
  `hard_negative` and `sparse_fresh_grad` flags.

## 3. Evaluation slices

Report every metric overall **and** per slice; a ranker that wins
overall but collapses on one slice is not shipped.

- **Role family:** AI/ML, Python Backend, Frontend, Data Analytics.
- **`fresh_grad_0_1yr`** vs **`experienced_2plus`**.
- **`sparse_resume`** (< 150 words) vs full resumes.
- **`hard_negative_rejection_rate`** — share of hard negatives kept
  out of the top 10; these are the false positives that matter.

Metrics: NDCG@10 (primary, uses the 0–3 grades) and Precision@5
for label ≥ 2, overall and per slice.
Baseline to beat: plain keyword overlap on required skills, scored
on this same file.

## 4. Versioning and freeze rules

- This file is **frozen at v1.0**. Its SHA-256 above is recorded
  here and in `golden_v1.jsonl.sha256`; CI/tests recompute the
  hash and fail if the file changed without a version bump.
- **Anti-overfitting split:** weights and thresholds may be tuned
  on `dev_eval.jsonl` (70 pairs) only. `holdout_eval.jsonl`
  (50 pairs) is locked, SHA-256-pinned and checked in CI/tests,
  and touched only at the Week 5/6 release to *report* final
  scores. Tuning on the holdout would inflate scores and prove
  nothing.
- Any label fix or new pair creates **v1.1+**: regenerate, record
  the new checksum, and re-report old vs new scores side by side so
  results stay comparable.
- The generator is deterministic, so the frozen file can always be
  reproduced and audited from `tools/generate_golden_set.py`.
