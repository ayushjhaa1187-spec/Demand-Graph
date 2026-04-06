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
# Sort terms by length (descending) to match "react.js" before "react" if needed,
# though here we map to the same thing.
COMPILED_SKILL_PATTERNS = [
    (re.compile(r"(?:^|\s|[\(\[\.,])" + re.escape(term) + r"(?:$|\s|[\)\]\.,])"), meta)
    for term, meta in SKILL_ONTOLOGY.items()
]

def extract_skills(text: str) -> List[Dict[str, str]]:
    """
    Extracts known skills from text using the ontology.
    Returns a list of unique dicts: [{'name': 'Python', 'category': 'Language'}, ...]
    """
    found_skills_map = {}
    normalized_text = text.lower()

    for pattern, meta in COMPILED_SKILL_PATTERNS:
        # Optimization: skip running regex search if we've already found this specific skill canonical name
        if meta["name"] not in found_skills_map and pattern.search(normalized_text):
            found_skills_map[meta["name"]] = meta

    return list(found_skills_map.values())

if __name__ == "__main__":
    test_desc = "We are looking for a Senior Engineer with React.js, Python, and experience in AWS. Knowledge of NextJS is a plus."
    print(f"Text: {test_desc}")
    extracted = extract_skills(test_desc)
    print(f"Extracted: {extracted}")
