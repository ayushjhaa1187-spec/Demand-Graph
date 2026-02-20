from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Text, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    domain = Column(String, unique=True, index=True)
    industry = Column(String)

    jobs = relationship("JobPost", back_populates="company")
    signals = relationship("DemandSignal", back_populates="company")

class JobPost(Base):
    __tablename__ = "job_posts"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"))
    title = Column(String)
    description = Column(Text)
    url = Column(String)
    posted_date = Column(DateTime, default=datetime.utcnow)

    company = relationship("Company", back_populates="jobs")
    skills = relationship("JobSkill", back_populates="job")

class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    category = Column(String) # Language, Framework, Cloud, etc.

    job_skills = relationship("JobSkill", back_populates="skill")

class JobSkill(Base):
    __tablename__ = "job_skills"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("job_posts.id"))
    skill_id = Column(Integer, ForeignKey("skills.id"))

    job = relationship("JobPost", back_populates="skills")
    skill = relationship("Skill", back_populates="job_skills")

class DemandSignal(Base):
    __tablename__ = "demand_signals"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"))
    signal_type = Column(String) # e.g., "Tech Adoption", "Hiring Spike"
    description = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    company = relationship("Company", back_populates="signals")
