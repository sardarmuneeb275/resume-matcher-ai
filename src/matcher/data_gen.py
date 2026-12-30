"""Seeded synthetic data generator for the Resume Matcher AI project.

Generates three datasets with a fixed random seed so that two runs
always produce byte-identical output files:

- 300 synthetic candidates
- 60 job postings
- 1,200 application outcomes spanning 6 months

The data deliberately includes realistic messiness (mixed casing,
skill aliases like "Node.js" vs "NodeJS", trailing spaces and
sparse fresh-graduate profiles) because later weeks clean and
normalize exactly these problems.

Run it with:
    python -m matcher.data_gen --seed 42 --out data/synthetic
"""

import json
import os
import random
from datetime import datetime, timedelta

SEED = 42
NUM_CANDIDATES = 300
NUM_JOBS = 60
NUM_OUTCOMES = 1200

CITIES = ["Lahore", "Karachi", "Islamabad", "Peshawar", "Multan"]

# Each skill has messy aliases, like real resumes do.
SKILL_ALIASES = {
    "Python": ["Python", "python", "PYTHON", "python "],
    "JavaScript": ["JavaScript", "javascript", "JS", "js"],
    "Node.js": ["Node.js", "NodeJS", "node.js", "Node"],
    "SQL": ["SQL", "sql", "MySQL", "PostgreSQL"],
    "Machine Learning": ["Machine Learning", "ML", "machine learning"],
    "Data Analysis": ["Data Analysis", "data analysis", "Pandas", "pandas"],
    "React": ["React", "react", "ReactJS", "react.js"],
    "FastAPI": ["FastAPI", "fastapi", "Fast API"],
    "Docker": ["Docker", "docker"],
    "Git": ["Git", "git", "GitHub"],
    "Excel": ["Excel", "excel", "MS Excel"],
    "Power BI": ["Power BI", "power bi", "PowerBI"],
    "Communication": ["Communication", "communication", "Teamwork"],
    "HTML": ["HTML", "html", "HTML5"],
    "CSS": ["CSS", "css", "CSS3"],
    "Vue": [" Vue3 ", "Vue.js", "vuejs", "Vue"],
    "C++": ["C++", "c++", "CPP"],
}

JOB_TITLES = [
    # Backend roles
    "Backend Developer", "Python Developer", "API Developer",
    # AI/ML roles
    "Machine Learning Engineer", "AI Engineer", "Data Science Intern",
    # Data roles
    "Data Analyst", "Business Intelligence Analyst", "Data Engineer",
    # Frontend roles
    "Frontend Developer", "Web Developer", "UI Developer",
]

FIRST_NAMES = [
    "Ali", "Ahmed", "Fatima", "Ayesha", "Hassan", "Usman", "Maryam",
    "Bilal", "Zainab", "Hamza", "Iqra", "Noor", "Omar", "Sana", "Talha",
    "Hira", "Danish", "Mahnoor", "Arslan", "Amna",
]
LAST_NAMES = [
    "Khan", "Ahmed", "Malik", "Hussain", "Raza", "Iqbal", "Shah",
    "Aslam", "Butt", "Akhtar", "Nawaz", "Farooq", "Aziz", "Mehmood",
]

START_DATE = datetime(2026, 1, 1)
END_DATE = datetime(2026, 6, 30)  # 6 months of timestamps


def _random_datetime(rng):
    """Return a random timestamp inside the 6-month window."""
    total_seconds = int((END_DATE - START_DATE).total_seconds())
    return START_DATE + timedelta(seconds=rng.randint(0, total_seconds))


def _pick_skills(rng, count):
    """Pick skills and return them in a messy alias form."""
    canonical = rng.sample(list(SKILL_ALIASES), count)
    return [rng.choice(SKILL_ALIASES[skill]) for skill in canonical]


def generate_candidates(rng):
    candidates = []
    for i in range(1, NUM_CANDIDATES + 1):
        years_exp = rng.choice([0, 0, 1, 1, 2, 2, 3, 4, 5, 6])
        # Fresh graduates (0 years) get sparse profiles.
        skill_count = rng.randint(1, 3) if years_exp == 0 else rng.randint(3, 7)
        skills = _pick_skills(rng, skill_count)
        name = rng.choice(FIRST_NAMES) + " " + rng.choice(LAST_NAMES)
        city = rng.choice(CITIES)
        candidates.append({
            "candidate_id": f"CAND-{i:04d}",
            "name": name,
            "city": city,
            "years_exp": years_exp,
            "raw_skills": skills,
            "resume_text": (
                f"{name} is a candidate from {city} with "
                f"{years_exp} years of experience. Skills include "
                f"{', '.join(skills)}."
            ),
        })
    return candidates


def generate_jobs(rng):
    jobs = []
    for i in range(1, NUM_JOBS + 1):
        required = _pick_skills(rng, rng.randint(3, 5))
        preferred = _pick_skills(rng, rng.randint(1, 3))
        jobs.append({
            "job_id": f"JOB-{i:03d}",
            "title": rng.choice(JOB_TITLES),
            "required_skills": required,
            "preferred_skills": preferred,
            "created_at": _random_datetime(rng).isoformat(),
        })
    return jobs


def generate_outcomes(rng, candidates, jobs):
    outcomes = []
    for _ in range(NUM_OUTCOMES):
        candidate = rng.choice(candidates)
        job = rng.choice(jobs)
        # Simple rule: more experience slightly improves shortlist chance.
        shortlist_probability = 0.20 + min(candidate["years_exp"], 5) * 0.05
        outcomes.append({
            "candidate_id": candidate["candidate_id"],
            "job_id": job["job_id"],
            "applied_at": _random_datetime(rng).isoformat(),
            "shortlisted": 1 if rng.random() < shortlist_probability else 0,
        })
    outcomes.sort(key=lambda row: row["applied_at"])
    return outcomes


def generate_all(seed=SEED):
    """Generate all three datasets deterministically from one seed."""
    rng = random.Random(seed)
    candidates = generate_candidates(rng)
    jobs = generate_jobs(rng)
    outcomes = generate_outcomes(rng, candidates, jobs)
    return candidates, jobs, outcomes


def write_jsonl(rows, path):
    """Write rows as JSON Lines with sorted keys for identical bytes."""
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n")


def main(output_dir=None, seed=SEED):
    if output_dir is None:
        project_root = os.path.dirname(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        output_dir = os.path.join(project_root, "data", "synthetic")
    os.makedirs(output_dir, exist_ok=True)

    candidates, jobs, outcomes = generate_all(seed=seed)
    write_jsonl(candidates, os.path.join(output_dir, "candidates.jsonl"))
    write_jsonl(jobs, os.path.join(output_dir, "jobs.jsonl"))
    write_jsonl(outcomes, os.path.join(output_dir, "outcomes.jsonl"))

    print(f"Generated {len(candidates)} candidates, {len(jobs)} jobs, "
          f"{len(outcomes)} outcomes (seed={seed})")
    print(f"Written to: {output_dir}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Generate seeded synthetic matcher data.")
    parser.add_argument("--seed", type=int, default=SEED,
                        help="Random seed (default: 42)")
    parser.add_argument("--out", default=None,
                        help="Output directory (default: data/synthetic)")
    args = parser.parse_args()
    main(output_dir=args.out, seed=args.seed)
