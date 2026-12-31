"""Tests for the skill taxonomy normalizer (Week 2, Task 2)."""

import json
from pathlib import Path

from matcher.taxonomy.normalizer import extract_skills

TAXONOMY_PATH = Path(__file__).resolve().parents[1] / "data" / "taxonomy.json"


def skills(text: str) -> list[str]:
    return extract_skills(text)["canonical_skills"]


def test_taxonomy_size():
    taxonomy = json.loads(TAXONOMY_PATH.read_text(encoding="utf-8"))
    assert len(taxonomy) >= 60
    assert sum(len(aliases) for aliases in taxonomy.values()) >= 80


def test_basic_aliases_normalize():
    assert skills("I use NodeJS, Vue 3, C++, sklearn") == [
        "cpp",
        "nodejs",
        "scikit-learn",
        "vue",
    ]


def test_job_description_spellings_match_same_canonical():
    assert skills("Node.js, Vue.js, C++, scikit-learn") == [
        "cpp",
        "nodejs",
        "scikit-learn",
        "vue",
    ]


def test_go_never_matches_google_or_good():
    assert skills("Google Sheets & good leadership") == []
    assert skills("Built services in Go and Golang") == ["go"]


def test_r_never_matches_react():
    assert skills("React developer") == ["react"]
    assert skills("Analysis in R and Python") == ["python", "r"]


def test_punctuation_skills():
    assert skills("C++, C# and .NET") == ["cpp", "csharp", "dotnet"]


def test_aspnet_prefers_longest_match():
    result = extract_skills("ASP.NET Core APIs")
    assert result["canonical_skills"] == ["dotnet"]
    assert result["matched_aliases"] == ["ASP.NET"]


def test_duplicates_are_unique_and_sorted():
    result = extract_skills("Python python PYTHON, SQL, python3")
    assert result["canonical_skills"] == ["python", "sql"]


def test_empty_text():
    assert extract_skills("") == {"canonical_skills": [], "matched_aliases": []}
    assert extract_skills("   ") == {"canonical_skills": [], "matched_aliases": []}


def test_no_skills_in_plain_text():
    assert skills("Hardworking team player with strong communication") == []


def test_case_insensitive():
    assert skills("PYTHON, Docker, KUBERNETES") == ["docker", "kubernetes", "python"]


def test_matched_aliases_keep_raw_form():
    result = extract_skills("Experience with NodeJS and sklearn")
    assert result["matched_aliases"] == ["NodeJS", "sklearn"]


def test_ml_data_stack():
    assert skills("Python, Pandas, NumPy, TensorFlow, PyTorch") == [
        "numpy",
        "pandas",
        "python",
        "pytorch",
        "tensorflow",
    ]


def test_frontend_stack():
    assert skills("TypeScript, React, HTML5, CSS3, Tailwind CSS") == [
        "css",
        "html",
        "react",
        "tailwind",
        "typescript",
    ]


def test_backend_and_databases():
    assert skills("FastAPI with PostgreSQL, Redis and MongoDB") == [
        "fastapi",
        "mongodb",
        "postgresql",
        "redis",
    ]


def test_devops_stack():
    assert skills("Docker, Kubernetes, AWS, Terraform, Jenkins") == [
        "aws",
        "docker",
        "jenkins",
        "kubernetes",
        "terraform",
    ]


def test_power_bi_spellings():
    assert skills("Power BI dashboards") == ["power-bi"]
    assert skills("PowerBI dashboards") == ["power-bi"]


def test_skill_at_start_and_end_of_text():
    assert skills("Python") == ["python"]
    assert skills("I love Python") == ["python"]


def test_skill_next_to_punctuation():
    assert skills("(Python), [SQL]; Docker.") == ["docker", "python", "sql"]


def test_java_does_not_match_javascript():
    assert skills("JavaScript only") == ["javascript"]
    assert skills("Java and JavaScript") == ["java", "javascript"]
