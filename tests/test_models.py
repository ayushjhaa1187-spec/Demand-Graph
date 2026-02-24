from datetime import datetime
from app.models import JobPost, Skill

def test_job_post_defaults():
    """
    Test that JobPost model correctly applies defaults for posted_date and skills.
    """
    # Create a JobPost without posted_date and skills
    job_data = {
        "company_id": "comp_123",
        "title": "Software Engineer",
        "description": "We are looking for a dev.",
        "url": "https://example.com/job"
    }
    job_post = JobPost(**job_data)

    # Check that posted_date is set and is close to now
    assert isinstance(job_post.posted_date, datetime)
    # Using utcnow() as the model uses it (though it's deprecated in Python 3.12+)
    now = datetime.utcnow()
    # Allowing for some delay in execution (5 seconds is plenty)
    assert abs((now - job_post.posted_date).total_seconds()) < 5

    # Check that skills is an empty list
    assert job_post.skills == []
    assert isinstance(job_post.skills, list)

def test_job_post_explicit_values():
    """
    Test that JobPost model correctly preserves explicit values.
    """
    # Create a JobPost with explicit values
    custom_date = datetime(2023, 1, 1)
    custom_skills = [Skill(name="Python", category="Language")]
    job_post = JobPost(
        company_id="comp_123",
        title="Software Engineer",
        description="We are looking for a dev.",
        url="https://example.com/job",
        posted_date=custom_date,
        skills=custom_skills
    )

    # Check that explicit values are preserved
    assert job_post.posted_date == custom_date
    assert len(job_post.skills) == 1
    assert job_post.skills[0].name == "Python"
    assert job_post.skills[0].category == "Language"
