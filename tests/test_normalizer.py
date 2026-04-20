import pytest
from app.normalizer import extract_skills

def test_extract_skills_basic():
    """Test extracting a single skill from simple text."""
    text = "We are looking for a Python developer."
    result = extract_skills(text)
    assert len(result) == 1
    assert result[0]["name"] == "Python"
    assert result[0]["category"] == "Language"

def test_extract_skills_multiple():
    """Test extracting multiple different skills."""
    text = "Experience with Python and AWS is required."
    result = extract_skills(text)
    # Result order is not guaranteed by the function logic, so we check names
    skill_names = {s["name"] for s in result}
    assert "Python" in skill_names
    assert "AWS" in skill_names
    assert len(result) == 2

def test_extract_skills_case_insensitive():
    """Test that skill extraction is case-insensitive."""
    text = "knowledge of python and REACT."
    result = extract_skills(text)
    skill_names = {s["name"] for s in result}
    assert "Python" in skill_names
    assert "React" in skill_names

def test_extract_skills_deduplication():
    """Test that the same skill mentioned multiple times (or with synonyms) is returned once."""
    text = "React, React.js, and reactjs developers."
    result = extract_skills(text)
    assert len(result) == 1
    assert result[0]["name"] == "React"

def test_extract_skills_punctuation():
    """Test skills at boundaries and with punctuation."""
    text = "[Python], (AWS); Docker."
    result = extract_skills(text)
    skill_names = {s["name"] for s in result}
    assert "Python" in skill_names
    assert "AWS" in skill_names
    assert "Docker" in skill_names
    assert len(result) == 3

def test_extract_skills_partial_match():
    """Test that partial matches (e.g. inside another word) are NOT extracted."""
    text = "The code is very pythonic and reactive."
    result = extract_skills(text)
    # 'python' is in 'pythonic', 'react' is in 'reactive'
    # The regex should prevent these matches
    assert result == []

def test_extract_skills_empty():
    """Test with empty string."""
    text = ""
    result = extract_skills(text)
    assert result == []

def test_extract_skills_no_skills():
    """Test with text containing no known skills."""
    text = "We need a project manager with strong communication skills."
    result = extract_skills(text)
    assert result == []

def test_extract_skills_special_chars():
    """Test extraction of skills with special characters like dots."""
    text = "Looking for Next.js and React.js experts."
    # 'Next.js' and 'React.js' are in ontology
    result = extract_skills(text)
    skill_names = {s["name"] for s in result}
    assert "Next.js" in skill_names
    assert "React" in skill_names
