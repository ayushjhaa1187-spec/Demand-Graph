import sys
import os
import unittest

# Add app directory to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.normalizer import extract_skills

class TestNormalizer(unittest.TestCase):

    def test_basic_extraction(self):
        text = "We are looking for a Senior Engineer with React.js, Python, and experience in AWS. Knowledge of NextJS is a plus."
        extracted = extract_skills(text)
        skill_names = sorted([skill['name'] for skill in extracted])
        expected = sorted(['Python', 'React', 'Next.js', 'AWS'])
        self.assertEqual(skill_names, expected)

    def test_substring_not_matched(self):
        text = "This is a reaction to the news."
        extracted = extract_skills(text)
        skill_names = [skill['name'] for skill in extracted]
        self.assertNotIn('React', skill_names)

    def test_punctuation_boundaries(self):
        text = "(Python) [Docker], Kubernetes."
        extracted = extract_skills(text)
        skill_names = sorted([skill['name'] for skill in extracted])
        expected = sorted(['Python', 'Docker', 'Kubernetes'])
        self.assertEqual(skill_names, expected)

    def test_case_insensitivity(self):
        text = "python PYTHON pYtHoN"
        extracted = extract_skills(text)
        skill_names = [skill['name'] for skill in extracted]
        self.assertEqual(skill_names, ['Python'])  # Should extract once

    def test_overlapping_terms(self):
        text = "react.js"
        extracted = extract_skills(text)
        self.assertEqual(len(extracted), 1)
        self.assertEqual(extracted[0]['name'], 'React')

if __name__ == '__main__':
    unittest.main()
