from pydantic import BaseModel, EmailStr
from typing import List, Optional, Dict
from datetime import datetime

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    user_type: str  # 'candidate' or 'recruiter'

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class ResumeUpload(BaseModel):
    filename: str

class ResumeResponse(BaseModel):
    id: int
    filename: str
    skills: List[str]
    experience_years: float
    education_level: int
    parsed_data: Dict
    
    class Config:
        from_attributes = True

class JobCreate(BaseModel):
    title: str
    description: str

class JobResponse(BaseModel):
    id: int
    title: str
    description: str
    required_skills: List[str]
    required_experience: float
    required_education: int
    
    class Config:
        from_attributes = True

class MatchResponse(BaseModel):
    id: int
    job_id: Optional[int] = None
    resume_id: Optional[int] = None
    job_title: Optional[str] = None
    candidate_name: Optional[str] = None
    final_score: float
    adjusted_score: float
    skill_score: float
    experience_score: float
    education_score: float
    matched_skills: List[str]
    missing_skills: List[str]
    explanation: Dict
    
    class Config:
        from_attributes = True

class FeedbackCreate(BaseModel):
    match_id: int
    action: str  # 'shortlisted', 'rejected', 'hired', 'applied', 'ignored'

class ChatbotRequest(BaseModel):
    message: str
    user_id: int

class ChatbotResponse(BaseModel):
    intent: str
    response: str
    data: Optional[Dict] = None
