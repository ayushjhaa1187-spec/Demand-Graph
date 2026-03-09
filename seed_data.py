import os
import sys
import asyncio
from datetime import datetime, timedelta
import random
from app.database import db
from app.normalizer import extract_skills

# Company Personas
companies_data = [
    {"name": "Nebula AI", "domain": "nebula.ai", "industry": "Artificial Intelligence"},
    {"name": "FinCorp Legacy", "domain": "fincorp.com", "industry": "Finance"},
    {"name": "Shopifyify", "domain": "shopifyify.io", "industry": "E-commerce"},
    {"name": "HealthPlus", "domain": "healthplus.org", "industry": "Healthcare"},
    {"name": "CyberGuard", "domain": "cyberguard.net", "industry": "Security"},
]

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

async def seed():
    # Security check: Prevent accidental execution in production
    env = os.environ.get("ENV", "development").lower()
    vercel_env = os.environ.get("VERCEL_ENV", "development").lower()
    if env == "production" or vercel_env == "production":
        print("Seed script aborted: Production environment detected.")
        return

    print("Clearing database...")
    await db.companies.delete_many({})
    await db.jobs.delete_many({})
    await db.signals.delete_many({})

    print("Seeding companies...")
    company_map = {}

    for c_data in companies_data:
        res = await db.companies.insert_one(c_data)
        company_map[c_data["name"]] = res.inserted_id

    print("Seeding jobs...")
    for company_name, company_id in company_map.items():
        # Get persona
        industry = next(c["industry"] for c in companies_data if c["name"] == company_name)
        templates = job_templates.get(industry, [])

        # Hiring burst logic
        num_jobs = random.randint(3, 8)
        if company_name == "Nebula AI":
            num_jobs = 15

        for _ in range(num_jobs):
            if not templates: continue
            title, desc_base = random.choice(templates)
            desc = f"{desc_base} We are looking for a {title} to join our team. {desc_base}"

            # Extract skills
            extracted = extract_skills(desc)
            # Normalize for Mongo (list of dicts)
            skills = [{"name": s["name"], "category": s["category"]} for s in extracted]

            job_doc = {
                "company_id": company_id, # ObjectId reference
                "title": title,
                "description": desc,
                "url": f"https://example.com/jobs/{random.randint(1000,9999)}",
                "posted_date": datetime.utcnow() - timedelta(days=random.randint(0, 30)),
                "skills": skills
            }
            await db.jobs.insert_one(job_doc)

    print("Calculating signals...")
    for company_name, company_id in company_map.items():
        job_count = await db.jobs.count_documents({"company_id": company_id})

        if job_count > 10:
            await db.signals.insert_one({
                "company_id": company_id,
                "signal_type": "Growth Acceleration",
                "description": f"Hiring velocity high: {job_count} open roles (Top 10%)",
                "created_at": datetime.utcnow()
            })

        if company_name == "FinCorp Legacy":
            # Check for Python adoption
            # Query jobs with Python skill
            has_python = await db.jobs.count_documents({
                "company_id": company_id,
                "skills.name": "Python"
            })

            if has_python > 0:
                await db.signals.insert_one({
                    "company_id": company_id,
                    "signal_type": "Tech Adoption",
                    "description": "Legacy bank adopting Modern Stack (Python detected)",
                    "created_at": datetime.utcnow()
                })

    print("Seeding complete.")

if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.run_until_complete(seed())
