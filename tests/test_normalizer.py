
import pytest

from src.matcher.taxonomy.normalizer import extract_skills


def test_python_matching():
    result = extract_skills("Python developer")
    assert "python" in result["canonical_skills"]


def test_python_alias():
    result = extract_skills("Experienced in Python3")
    assert "python" in result["canonical_skills"]


def test_case_insensitive():
    result = extract_skills("PYTHON AND JAVA")
    assert "python" in result["canonical_skills"]
    assert "java" in result["canonical_skills"]


def test_cpp_matching():
    result = extract_skills("C++ developer")
    assert "cpp" in result["canonical_skills"]


def test_csharp_matching():
    result = extract_skills("C# developer")
    assert "csharp" in result["canonical_skills"]


def test_dotnet_matching():
    result = extract_skills(".NET developer")
    assert "dotnet" in result["canonical_skills"]


def test_nodejs_matching():
    result = extract_skills("Node.js developer")
    assert "nodejs" in result["canonical_skills"]


def test_go_matching():
    result = extract_skills("Go programming language")
    assert "go" in result["canonical_skills"]


def test_google_does_not_match_go():
    result = extract_skills("Google developer")
    assert "go" not in result["canonical_skills"]


def test_react_does_not_match_r():
    result = extract_skills("React developer")
    assert "r" not in result["canonical_skills"]


def test_duplicate_skills():
    result = extract_skills("Python Python Python")
    assert result["canonical_skills"].count("python") == 1


def test_empty_input():
    result = extract_skills("")
    assert result["canonical_skills"] == []
    assert result["matched_aliases"] == []


def test_whitespace_input():
    result = extract_skills("   ")
    assert result["canonical_skills"] == []


def test_multiple_skills():
    result = extract_skills("Python, Java and Docker")
    assert set(result["canonical_skills"]) == {
        "python", "java", "docker"
    }


def test_matched_alias_preserves_original_text():
    result = extract_skills("I know PYTHON and Node.js")
    assert "PYTHON" in result["matched_aliases"]
    assert "Node.js" in result["matched_aliases"]


def test_results_are_sorted():
    result = extract_skills("Python, Java, Docker")
    assert result["canonical_skills"] == sorted(
        result["canonical_skills"]
    )


def test_non_string_input():
    with pytest.raises(TypeError):
        extract_skills(None)
