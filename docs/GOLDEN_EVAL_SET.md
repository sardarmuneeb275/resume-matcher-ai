# Golden Evaluation Set — Structured Spec (Week 2, Task 3)

Version: **v1.0 (frozen)**
File: `data/golden_eval/golden_pairs.jsonl` (120 candidate–job pairs)
SHA-256: `4be27603fe9dc242f64a0e72118ae0e9d685ce7e0b1dae8d62e1416cdf2ffe02`
Generator: `tools/generate_golden_set.py` (deterministic; re-running it
reproduces the file byte-for-byte and rewrites
`data/golden_eval/golden_pairs.jsonl.sha256`).

Purpose: prove the Week 3 hybrid ranker beats plain keyword search.
Every experiment is scored on this exact frozen yardstick, so score
changes mean the ranker changed — never the test.

## 1. Four-tier labeling rubric (0–3)

Labels are assigned against the job's **required (mandatory) skills**
only. Preferred skills never raise a label by themselves.

| Label | Meaning | Boundary rule |
|---|---|---|
| 3 | Ideal shortlist | Matches **all** required skills, or all but one **and** has a deployed/project proof of the missing area. Reviewer would shortlist today. |
| 2 | Strong match | Matches **≥ half** the required skills including the family's core language/tool, missing pieces are ramp-up-able in weeks (e.g. Flask instead of FastAPI). |
| 1 | Adjacent / stretch | Shares the core language or domain but **< half** the required skills and no proof of the job's main work (e.g. Python data analysis for a backend API role). |
| 0 | Hard negative / mismatch | **Zero** required-skill overlap in the core stack, whatever the candidate's title says (e.g. "Backend Engineer" with Java Spring Boot + Oracle for a Python role). |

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

Label distribution: 3 → 28, 2 → 32, 1 → 28, 0 → 32.

- **Hard negatives: 24/120 = 20%.** Similar job title, wrong core
  stack (e.g. Django/PostgreSQL candidate for a React role). These
  are the pairs keyword search fails on, so they carry the signal.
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

- **Role family:** AI/ML, Backend, Frontend, Data.
- **Experience:** fresh grad (0 years, sparse flag) vs experienced.
- **Resume length:** short (sparse, ≤ 2 skills) vs long (full list).
- **Negative type:** hard negatives vs easy negatives — the false
  positives that matter are hard negatives ranked in the top 10.

Metrics: NDCG@10 (primary, uses the 0–3 grades), Precision@5 for
label ≥ 2, and hard-negative intrusion rate in the top 10.
Baseline to beat: plain keyword overlap on required skills, scored
on this same file.

## 4. Versioning and freeze rules

- This file is **frozen at v1.0**. Its SHA-256 above is recorded
  here and in `golden_pairs.jsonl.sha256`; CI/tests recompute the
  hash and fail if the file changed without a version bump.
- **No hyperparameter tuning on this set.** Weights and thresholds
  are tuned on the Week 1 synthetic outcomes (train/validation
  split); the golden set is touched only to *report* final scores,
  like a holdout test set. Tuning on it would inflate scores and
  prove nothing.
- Any label fix or new pair creates **v1.1+**: regenerate, record
  the new checksum, and re-report old vs new scores side by side so
  results stay comparable.
- The generator is deterministic, so the frozen file can always be
  reproduced and audited from `tools/generate_golden_set.py`.
