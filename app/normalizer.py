import re
from typing import List, Dict

# The Ontology: Map raw terms to canonical skills and categories
SKILL_ONTOLOGY = {
    "python": {"name": "Python", "category": "Language"},
    "py": {"name": "Python", "category": "Language"},
    "fastapi": {"name": "FastAPI", "category": "Framework"},
    "flask": {"name": "Flask", "category": "Framework"},
    "django": {"name": "Django", "category": "Framework"},
    "react": {"name": "React", "category": "Frontend"},
    "reactjs": {"name": "React", "category": "Frontend"},
    "react.js": {"name": "React", "category": "Frontend"},
    "next.js": {"name": "Next.js", "category": "Frontend"},
    "nextjs": {"name": "Next.js", "category": "Frontend"},
    "typescript": {"name": "TypeScript", "category": "Language"},
    "ts": {"name": "TypeScript", "category": "Language"},
    "aws": {"name": "AWS", "category": "Cloud"},
    "amazon web services": {"name": "AWS", "category": "Cloud"},
    "gcp": {"name": "GCP", "category": "Cloud"},
    "google cloud": {"name": "GCP", "category": "Cloud"},
    "azure": {"name": "Azure", "category": "Cloud"},
    "postgresql": {"name": "PostgreSQL", "category": "Database"},
    "postgres": {"name": "PostgreSQL", "category": "Database"},
    "sql": {"name": "SQL", "category": "Language"},
    "docker": {"name": "Docker", "category": "DevOps"},
    "kubernetes": {"name": "Kubernetes", "category": "DevOps"},
    "k8s": {"name": "Kubernetes", "category": "DevOps"},
    "terraform": {"name": "Terraform", "category": "DevOps"},
    "openai": {"name": "OpenAI", "category": "AI"},
    "llm": {"name": "LLM", "category": "AI"},
    "machine learning": {"name": "Machine Learning", "category": "AI"},
    "ml": {"name": "Machine Learning", "category": "AI"},
    "pytorch": {"name": "PyTorch", "category": "AI"},
    "tensorflow": {"name": "TensorFlow", "category": "AI"},
}

# Pre-compile regex patterns for performance
SKILL_PATTERNS = []
for term, meta in SKILL_ONTOLOGY.items():
    # Escape special chars like . +
    pattern_str = r"(?:^|\s|[\(\[\.,])" + re.escape(term) + r"(?:$|\s|[\)\]\.,])"
    SKILL_PATTERNS.append((re.compile(pattern_str), meta))

def extract_skills(text: str) -> List[Dict[str, str]]:
    """
    Extracts known skills from text using the ontology.
    Returns a list of unique dicts: [{'name': 'Python', 'category': 'Language'}, ...]
    """
    found_skills_map = {}
    normalized_text = text.lower()

    # Sort terms by length (descending) to match "react.js" before "react" if needed,
    # though here we map to the same thing.

    for pattern, meta in SKILL_PATTERNS:
        if pattern.search(normalized_text):
            found_skills_map[meta["name"]] = meta

    return list(found_skills_map.values())

if __name__ == "__main__":
    test_desc = "We are looking for a Senior Engineer with React.js, Python, and experience in AWS. Knowledge of NextJS is a plus."
    print(f"Text: {test_desc}")
    extracted = extract_skills(test_desc)
    print(f"Extracted: {extracted}")
