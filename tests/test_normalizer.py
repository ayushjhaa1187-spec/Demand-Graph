import pytest
from app.normalizer import extract_skills

def test_extract_skills_empty_or_no_match():
    assert extract_skills("") == []
    assert extract_skills("No related technologies here.") == []

def test_extract_skills_case_insensitivity():
    skills = extract_skills("I know PYTHON, javascript, and React")
    assert {"name": "Python", "category": "Language"} in skills
    assert {"name": "React", "category": "Frontend"} in skills
    assert len(skills) == 2

def test_extract_skills_boundary_matches():
    # "typescripting" should not match "typescript" or "ts"
    assert extract_skills("typescripting and pying") == []
    # Test valid boundaries
    assert extract_skills("experience with (python)") == [{"name": "Python", "category": "Language"}]

    skills = extract_skills("tools: docker, aws.")
    assert {"name": "Docker", "category": "DevOps"} in skills
    assert {"name": "AWS", "category": "Cloud"} in skills
    assert len(skills) == 2

def test_extract_skills_special_characters():
    skills = extract_skills("We use Next.js, React.js and C# (though C# isn't in ontology)")
    assert {"name": "Next.js", "category": "Frontend"} in skills
    assert {"name": "React", "category": "Frontend"} in skills
    assert len(skills) == 2

def test_extract_skills_deduplication():
    # Both 'py' and 'python' map to 'Python'
    skills = extract_skills("I write py and python code")
    assert len(skills) == 1
    assert skills[0] == {"name": "Python", "category": "Language"}

def test_extract_skills_complex_sentence():
    text = "Looking for a DevOps engineer with k8s, docker, and terraform on Amazon Web Services. Must know python and fastAPI."
    skills = extract_skills(text)
    names = [s["name"] for s in skills]
    assert "Kubernetes" in names
    assert "Docker" in names
    assert "Terraform" in names
    assert "AWS" in names
    assert "Python" in names
    assert "FastAPI" in names
    assert len(skills) == 6
