# Engineering RFC: Smart Resume-to-Job Matching Assistant

**Author:** Muhammad Muneeb ul Hassan
**Status:** Proposed (Week 1, Task 2)
**Scale target:** 50,000 candidates, 5,000 active jobs

## Problem

Employers and fresh graduates distrust "black-box" AI scores. A bare
"64% Match" with no explanation does not tell a candidate what to
improve, and does not tell an employer why a candidate was ranked
there. This RFC specifies an end-to-end matcher that is fast enough
for production scale and explainable enough to be trusted: every
score comes with the matched skills, the missing skills, a breakdown
of how the score was computed, and one concrete upskilling tip.

## 1. Two-Stage Architecture Flow

Scoring every candidate against every job (50,000 x 5,000 = 250
million pairs) with a detailed model is far too slow. The system
therefore works in two stages, the standard recall-then-rank pattern
used by production search and recommendation systems.

**Offline indexing.** Whenever a job is published or edited, its canonical skill set and TF-IDF/MiniLM embedding vector are precomputed and stored, so online requests never pay indexing cost.

**Stage 1 — Fast recall (< 20 ms).** For a given candidate, retrieve
the top-100 most promising jobs out of 5,000. Two cheap signals are
combined:

- A **skill inverted index**: a dictionary from each canonical skill
  to the list of jobs requiring it. Jobs sharing the candidate's
  skills are counted and ranked by overlap. This is a few dictionary
  lookups, so it runs in single-digit milliseconds.
- **Vector search** over pre-computed job embeddings (cosine
  similarity), which catches related skills the exact index misses
  (for example, "Pandas" experience being relevant to a "Data
  Analysis" job).

The union of both lists, deduplicated and capped at 100, is passed
to Stage 2. Stage 1 optimises for *recall* — not missing good jobs —
not for perfect ordering.

**Stage 2 — Explainable re-ranker (< 80 ms).** Only the 100
surviving jobs get the expensive, detailed scoring. For each job the
re-ranker computes a transparent 0–100 score from named components:
transparent weights: 0.55 mandatory skills + 0.20 preferred skills
+ 0.15 text/semantic cosine + 0.10 experience alignment. If less
than 50% of mandatory skills match, the total score is capped at 55,
so a candidate missing most requirements can never look like a strong
match through preferred skills alone. It
also computes `matched_required` and `missing_required` skill lists
by set comparison against the canonical taxonomy (Section 2). Because
the score is a weighted sum of named parts, every point can be
explained — there is no black box. 100 jobs x a few set operations
each fits comfortably in the 80 ms budget on a normal CPU.

Total budget: p95 under 150 ms per candidate, with no paid API keys.

## 2. Canonical Skill Taxonomy Design

Real resumes write the same skill many ways, so before any matching,
every raw skill string is normalised: lowercased, stripped of extra
whitespace, then mapped through an alias table to one canonical
skill ID. The matcher only ever compares canonical IDs.

| Raw aliases | Canonical skill |
|---|---|
| Vue3, Vue.js, vuejs, Vue | `vue` |
| scikit-learn, sklearn, Scikit Learn | `scikit-learn` |
| Postgres, PostgreSQL, psql | `postgresql` |
| Node.js, NodeJS, node, Node | `node.js` |
| JS, JavaScript, javascript | `javascript` |
| ML, Machine Learning, machine-learning | `machine-learning` |
| PowerBI, Power BI, power-bi | `power-bi` |
| ReactJS, React.js, React | `react` |
| MySQL, mysql, SQL (when listed alone with a database context) | `mysql` |
| MS Excel, Excel, excel | `excel` |

Unknown skills are kept as their normalised string rather than
dropped, and logged so the taxonomy can grow from real data.

**Mandatory vs. nice-to-have.** Each job stores two separate lists:
`required_skills` (mandatory) and `preferred_skills` (nice-to-have).
They are never merged. Missing a mandatory skill reduces the score
heavily and appears in `missing_required`; missing a preferred skill
only loses a small bonus. This separation is what makes the
explanation honest: a candidate can see exactly which requirement
they fail and which bonus they missed.

## 3. Explainable API JSON Contract

The Week 3 FastAPI endpoint `POST /match` returns one object per
recommended job. The exact contract is:

```json
{
  "candidate_id": "CAND-0042",
  "job_id": "JOB-017",
  "job_title": "Data Science Intern",
  "score": 74.5,
  "matched_required": ["python", "sql", "pandas"],
  "missing_required": ["scikit-learn"],
  "matched_preferred": ["power-bi"],
  "breakdown": {"mandatory": 41.3, "preferred": 15.0, "semantic": 10.2, "experience": 8.0},
  "model_version": "hybrid-v1.0",
  "fallback_used": false,
  "upskilling_tip": "Learn scikit-learn basics (train/test split, Logistic Regression) to unlock this and 214 similar jobs."
}
```

Rules: `score` is a float 0–100 and always equals the sum of the
`breakdown` values (maxima 55 + 20 + 15 + 10, matching the Stage 2
weights). `fallback_used` is true only when the semantic module was
unavailable and the deterministic ontology score was served instead. Skill lists
contain canonical IDs only. `model_version` is included in every
response so any score can be traced to the exact model that produced
it. `upskilling_tip` names the single missing required skill that
appears most often across the candidate's top-100 jobs, so the advice
is the highest-value next step, not a generic suggestion.

## 4. Anti-Leakage Split, Fairness & Fallback Policy

**Chronological split.** Historical applications are split by time —
for example Jan–Apr train, May validation, Jun test — never randomly.
A random split leaks the future into training: the same candidate's
later application, or a job posted after the training period, can
appear on both sides, inflating offline scores. In production the
model only ever predicts the future from the past, so evaluation must
do the same. Chronological splitting gives an honest estimate of
real-world performance.

**Fairness — excluded proxy features.** The following are never used
as scoring features, directly or through proxies: candidate name, gender, age, CNIC, home address, university tier,
and city-based stereotypes (for example assuming candidates from a
certain city are stronger). City is used only as
an explicit user-chosen location filter, never as a quality signal.
Resume text embeddings are checked for proxy leakage, because a
model can relearn excluded attributes from names or institution
mentions. Scores must depend on skills and experience only.

**Fallback policy.** If the embedding model fails to load (missing
file, out of memory, version mismatch), the system degrades instead
of crashing: Stage 1 falls back to the skill inverted index alone,
and Stage 2 sets the `semantic_similarity` component to 0 and
re-normalises the remaining weights so scores stay on the 0–100
scale. The response still returns matched/missing skills and the
breakdown, `fallback_used: true` is set in the response, and an alert is logged.
The p95 latency SLO of 150 ms still applies in fallback mode. A slightly
weaker but explainable answer is always better than an error page.
