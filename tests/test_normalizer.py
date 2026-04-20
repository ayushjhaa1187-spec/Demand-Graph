import pytest
from app.normalizer import extract_skills

def test_extract_skills_empty():
    assert extract_skills("") == []

def test_extract_skills_no_match():
    assert extract_skills("This text contains no known skills like randomtextstuff.") == []

def test_extract_skills_basic_match():
    result = extract_skills("We use Python and React")
    # Python -> {'name': 'Python', 'category': 'Language'}
    # React -> {'name': 'React', 'category': 'Frontend'}
    assert len(result) == 2
    assert {"name": "Python", "category": "Language"} in result
    assert {"name": "React", "category": "Frontend"} in result

def test_extract_skills_case_insensitive():
    result = extract_skills("pYtHoN and rEaCt.jS")
    assert len(result) == 2
    assert {"name": "Python", "category": "Language"} in result
    assert {"name": "React", "category": "Frontend"} in result

def test_extract_skills_punctuation():
    result = extract_skills("Skills: Python, React.js, and AWS.")
    assert len(result) == 3
    assert {"name": "Python", "category": "Language"} in result
    assert {"name": "React", "category": "Frontend"} in result
    assert {"name": "AWS", "category": "Cloud"} in result

def test_extract_skills_multiple_mentions():
    result = extract_skills("Python is great. I write Python daily.")
    assert len(result) == 1
    assert {"name": "Python", "category": "Language"} in result

def test_extract_skills_substring_no_match():
    # 'pythonic' contains 'python', 'reactor' contains 'react'
    result = extract_skills("I write pythonic code and build reactor components.")
    assert len(result) == 0

def test_extract_skills_bracket_punctuation():
    result = extract_skills("Skills needed: [Python], (React.js)")
    assert len(result) == 2
    assert {"name": "Python", "category": "Language"} in result
    assert {"name": "React", "category": "Frontend"} in result
