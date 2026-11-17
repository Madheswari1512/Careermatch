from sqlalchemy import Column, Integer, String, Float, JSON, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    full_name = Column(String)
    user_type = Column(String)  # 'candidate' or 'recruiter'
    created_at = Column(DateTime, default=datetime.utcnow)
    
    resumes = relationship("Resume", back_populates="user")
    jobs = relationship("Job", back_populates="recruiter")
    feedback = relationship("Feedback", back_populates="user")

class Resume(Base):
    __tablename__ = "resumes"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    filename = Column(String)
    raw_text = Column(Text)
    parsed_data = Column(JSON)  # Structured resume data
    skills = Column(JSON)  # List of extracted skills
    experience_years = Column(Float)
    education_level = Column(Integer)  # 1=Diploma, 2=Bachelor, 3=Master, 4=PhD
    certifications = Column(JSON)
    tfidf_vector = Column(JSON)  # Serialized vector
    skill_vector = Column(JSON)  # Binary skill vector
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("User", back_populates="resumes")
    matches = relationship("Match", back_populates="resume")

class Job(Base):
    __tablename__ = "jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    recruiter_id = Column(Integer, ForeignKey("users.id"))
    title = Column(String, index=True)
    description = Column(Text)
    required_skills = Column(JSON)
    optional_skills = Column(JSON)
    required_experience = Column(Float)
    required_education = Column(Integer)
    parsed_data = Column(JSON)
    tfidf_vector = Column(JSON)
    skill_vector = Column(JSON)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    recruiter = relationship("User", back_populates="jobs")
    matches = relationship("Match", back_populates="job")

class Match(Base):
    __tablename__ = "matches"
    
    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id"))
    job_id = Column(Integer, ForeignKey("jobs.id"))
    skill_score = Column(Float)
    experience_score = Column(Float)
    education_score = Column(Float)
    certification_score = Column(Float)
    final_score = Column(Float)
    adjusted_score = Column(Float)  # After feedback
    matched_skills = Column(JSON)
    missing_skills = Column(JSON)
    explanation = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    resume = relationship("Resume", back_populates="matches")
    job = relationship("Job", back_populates="matches")

class Feedback(Base):
    __tablename__ = "feedback"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    match_id = Column(Integer, ForeignKey("matches.id"))
    action = Column(String)  # 'shortlisted', 'rejected', 'hired', 'applied', 'ignored'
    feedback_type = Column(String)  # 'recruiter' or 'candidate'
    weight = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="feedback")

class SkillTaxonomy(Base):
    __tablename__ = "skill_taxonomy"
    
    id = Column(Integer, primary_key=True, index=True)
    skill_name = Column(String, unique=True, index=True)
    category = Column(String)  # 'programming', 'framework', 'tool', 'soft_skill', etc.
    aliases = Column(JSON)  # Alternative names
