"""Tests for the skill taxonomy normalizer (Week 2, Task 2)."""

import json
from pathlib import Path

from matcher.taxonomy.normalizer import SkillNormalizer, extract_skills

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
    empty = {"canonical_skills": [], "matched_aliases": [], "count": 0}
    assert extract_skills("") == empty
    assert extract_skills("   ") == empty
    assert extract_skills(None) == empty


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


def test_benchmark_case_punctuation_and_vue3():
    assert skills("Built APIs in C++, Node.js, and Vue3") == ["cpp", "nodejs", "vue"]


def test_benchmark_case_zero_false_positives():
    assert skills("Used Google Analytics and React for good growth") == ["react"]


def test_oversized_input_is_capped():
    big = "Python " + ("filler text " * 10000) + " Docker"
    result = extract_skills(big)  # ~130KB, capped at 50KB
    assert result["canonical_skills"] == ["python"]
    assert result["count"] == 1


def test_skill_normalizer_class():
    normalizer = SkillNormalizer(TAXONOMY_PATH)
    result = normalizer.extract("NodeJS and sklearn")
    assert result["canonical_skills"] == ["nodejs", "scikit-learn"]
    assert result["count"] == 2
    assert normalizer.extract(None)["count"] == 0
