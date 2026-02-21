import unittest
from app.normalizer import extract_skills, SKILL_ONTOLOGY

class TestNormalizer(unittest.TestCase):
    def test_extract_skills(self):
        text = "We are looking for a Senior Engineer with React.js, Python, and experience in AWS. Knowledge of NextJS is a plus."
        skills = extract_skills(text)
        skill_names = sorted([s["name"] for s in skills])
        # Note: "NextJS" maps to "Next.js", "React.js" maps to "React"
        expected = sorted(["React", "Python", "AWS", "Next.js"])
        self.assertEqual(skill_names, expected)

    def test_all_ontology_terms(self):
        # Ensure every term in ontology can be extracted
        for term, meta in SKILL_ONTOLOGY.items():
            # Use distinct boundaries to ensure regex works
            text = f"Skill: {term}."
            skills = extract_skills(text)
            found_names = [s["name"] for s in skills]
            self.assertIn(meta["name"], found_names, f"Failed to extract term '{term}' which should map to '{meta['name']}'")

if __name__ == '__main__':
    unittest.main()
