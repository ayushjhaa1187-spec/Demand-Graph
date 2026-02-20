import random
from datetime import datetime, timedelta
from app.database import SessionLocal, engine, Base
from app.models import Company, JobPost, Skill, JobSkill, DemandSignal
from app.normalizer import extract_skills

# Ensure tables exist
Base.metadata.create_all(bind=engine)

db = SessionLocal()

# Cleanup existing
db.query(JobSkill).delete()
db.query(JobPost).delete()
db.query(Company).delete()
db.query(Skill).delete()
db.query(DemandSignal).delete()
db.commit()

# --- 1. Seed Skills (derived from normalizer for reference, though we extract dynamically) ---
# We don't strictly need to seed the 'Skill' table first if we check existence,
# but let's be clean.

# --- 2. Define Company Personas ---
companies_data = [
    {"name": "Nebula AI", "domain": "nebula.ai", "industry": "Artificial Intelligence"},
    {"name": "FinCorp Legacy", "domain": "fincorp.com", "industry": "Finance"},
    {"name": "Shopifyify", "domain": "shopifyify.io", "industry": "E-commerce"},
    {"name": "HealthPlus", "domain": "healthplus.org", "industry": "Healthcare"},
    {"name": "CyberGuard", "domain": "cyberguard.net", "industry": "Security"},
]

companies = []
for c in companies_data:
    comp = Company(name=c["name"], domain=c["domain"], industry=c["industry"])
    db.add(comp)
    companies.append(comp)
db.commit()
for c in companies:
    db.refresh(c)

# --- 3. Generate Jobs based on Persona ---

job_templates = {
    "Artificial Intelligence": [
        ("Senior AI Engineer", "Build LLM pipelines using Python, PyTorch, and OpenAI APIs."),
        ("ML Ops Engineer", "Deploy models to AWS using Docker and Kubernetes."),
        ("Data Scientist", "Analyze data with Python and SQL."),
    ],
    "Finance": [
        ("Backend Developer", "Maintain legacy Java systems and migrate to Python/FastAPI."),
        ("Data Analyst", "SQL reporting and Excel macros."),
        ("Security Analyst", "Monitor logs and ensure compliance."),
    ],
    "E-commerce": [
        ("Frontend Engineer", "Build storefronts with React.js, Next.js and TypeScript."),
        ("Full Stack Developer", "React and Node.js/Python backend. Experience with AWS."),
        ("DevOps Engineer", "Manage Terraform and CI/CD pipelines."),
    ],
    "Healthcare": [
        ("Software Engineer", "Build patient portals using React and Python."),
        ("IT Support", "Help desk and system administration."),
    ],
    "Security": [
        ("Penetration Tester", "Test web apps for vulnerabilities."),
        ("Security Engineer", "Implement security controls in AWS and Azure."),
    ]
}

print("Seeding jobs...")

for company in companies:
    templates = job_templates.get(company.industry, [])

    # Randomly assign a "hiring burst" to one company
    num_jobs = random.randint(3, 8)
    if company.name == "Nebula AI":
        num_jobs = 15 # Signal: High growth

    for _ in range(num_jobs):
        if not templates: continue
        title, desc_base = random.choice(templates)

        # Vary description slightly to simulate real scraping
        desc = f"{desc_base} We are looking for a {title} to join our team. {desc_base}"

        job = JobPost(
            company_id=company.id,
            title=title,
            description=desc,
            url=f"https://{company.domain}/jobs/{random.randint(1000,9999)}",
            posted_date=datetime.utcnow() - timedelta(days=random.randint(0, 30))
        )
        db.add(job)
        db.flush() # get ID

        # Extract and Link Skills
        extracted = extract_skills(desc)
        for skill_meta in extracted:
            # Check if skill exists
            skill = db.query(Skill).filter(Skill.name == skill_meta["name"]).first()
            if not skill:
                skill = Skill(name=skill_meta["name"], category=skill_meta["category"])
                db.add(skill)
                db.flush()

            # Link
            js = JobSkill(job_id=job.id, skill_id=skill.id)
            db.add(js)

db.commit()

# --- 4. Generate Demand Signals (Derived) ---
# In a real app, this would be a background job. Here we calculate it.

print("Calculating signals...")

# Signal: High Hiring Velocity (Nebula AI)
for company in companies:
    job_count = db.query(JobPost).filter(JobPost.company_id == company.id).count()
    if job_count > 10:
        sig = DemandSignal(
            company_id=company.id,
            signal_type="Growth Acceleration",
            description=f"Hiring velocity high: {job_count} open roles (Top 10%)"
        )
        db.add(sig)

    # Signal: Tech Adoption (e.g., Migrating to Python in Finance)
    if company.name == "FinCorp Legacy":
        # Check if they are hiring for Python
        has_python = db.query(JobSkill).join(Skill).join(JobPost).filter(
            JobPost.company_id == company.id,
            Skill.name == "Python"
        ).count()

        if has_python > 0:
             sig = DemandSignal(
                company_id=company.id,
                signal_type="Tech Adoption",
                description="Legacy bank adopting Modern Stack (Python detected)"
            )
             db.add(sig)

db.commit()
print("Seeding complete.")
