from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from datetime import timedelta
import os
import shutil
from typing import List

from app.database import engine, get_db, Base
from app.models import User, Resume, Job, Match, Feedback
from app.schemas import *
from app.auth import (
    get_password_hash, verify_password, create_access_token,
    get_current_user, ACCESS_TOKEN_EXPIRE_MINUTES
)
from app.resume_parser import ResumeParser
from app.jd_parser import JobDescriptionParser
from app.matching_engine import MatchingEngine
from app.hybrid_model import HybridRecommendationModel
from app.feedback_engine import FeedbackEngine
from app.report_generator import ReportGenerator
from app.chatbot import CareerChatbot
from app.ats_checker import ATSChecker

# Create tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(title="CareerMatch API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
resume_parser = ResumeParser()
jd_parser = JobDescriptionParser()
matching_engine = MatchingEngine()
hybrid_model = HybridRecommendationModel()
feedback_engine = FeedbackEngine()
report_generator = ReportGenerator()
chatbot = CareerChatbot()
ats_checker = ATSChecker()

# Create upload directory
os.makedirs("uploads", exist_ok=True)

@app.get("/")
def read_root():
    return {"message": "CareerMatch API - AI Driven Career & Job Alignment System"}

# Authentication endpoints
@app.post("/register", response_model=Token)
def register(user: UserCreate, db: Session = Depends(get_db)):
    """Register new user"""
    # Check if user exists
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    hashed_password = get_password_hash(user.password)
    new_user = User(
        email=user.email,
        hashed_password=hashed_password,
        full_name=user.full_name,
        user_type=user.user_type
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/token", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Login user"""
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/users/me")
def read_users_me(current_user: User = Depends(get_current_user)):
    """Get current user info"""
    return {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "user_type": current_user.user_type
    }

# Resume endpoints
@app.post("/resumes/upload", response_model=ResumeResponse)
async def upload_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload and parse resume"""
    if current_user.user_type != 'candidate':
        raise HTTPException(status_code=403, detail="Only candidates can upload resumes")
    
    # Save file
    file_path = f"uploads/{current_user.id}_{file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        # Parse resume
        parsed_data = resume_parser.parse_resume(file_path)
        
        # Create resume record
        resume = Resume(
            user_id=current_user.id,
            filename=file.filename,
            raw_text=parsed_data['raw_text'],
            parsed_data=parsed_data,
            skills=parsed_data['skills'],
            experience_years=parsed_data['experience_years'],
            education_level=parsed_data['education_level'],
            certifications=parsed_data['certifications'],
            tfidf_vector=parsed_data['tfidf_vector'],
            skill_vector=parsed_data['skill_vector']
        )
        
        db.add(resume)
        db.commit()
        db.refresh(resume)
        
        return resume
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing resume: {str(e)}")

@app.get("/resumes/me", response_model=List[ResumeResponse])
def get_my_resumes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's resumes"""
    resumes = db.query(Resume).filter(Resume.user_id == current_user.id).all()
    return resumes

# Job endpoints
@app.post("/jobs", response_model=JobResponse)
def create_job(
    job: JobCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create new job posting"""
    if current_user.user_type != 'recruiter':
        raise HTTPException(status_code=403, detail="Only recruiters can create jobs")
    
    # Parse job description
    parsed_data = jd_parser.parse_job_description(job.description)
    
    # Create job record
    new_job = Job(
        recruiter_id=current_user.id,
        title=job.title,
        description=job.description,
        required_skills=parsed_data['required_skills'],
        optional_skills=parsed_data['optional_skills'],
        required_experience=parsed_data['required_experience'],
        required_education=parsed_data['required_education'],
        parsed_data=parsed_data,
        tfidf_vector=parsed_data['tfidf_vector'],
        skill_vector=parsed_data['skill_vector']
    )
    
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    
    return new_job

@app.get("/jobs", response_model=List[JobResponse])
def get_jobs(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all active jobs"""
    jobs = db.query(Job).filter(Job.is_active == True).offset(skip).limit(limit).all()
    return jobs

@app.get("/jobs/me", response_model=List[JobResponse])
def get_my_jobs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current recruiter's jobs"""
    if current_user.user_type != 'recruiter':
        raise HTTPException(status_code=403, detail="Only recruiters can access this")
    
    jobs = db.query(Job).filter(Job.recruiter_id == current_user.id).all()
    return jobs

# Matching endpoints
@app.post("/matches/generate")
def generate_matches(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate matches for current user"""
    if current_user.user_type == 'candidate':
        # Match candidate's resume to all jobs
        resumes = db.query(Resume).filter(Resume.user_id == current_user.id).all()
        if not resumes:
            raise HTTPException(status_code=400, detail="No resume found. Please upload a resume first.")
        
        resume = resumes[0]  # Use latest resume
        jobs = db.query(Job).filter(Job.is_active == True).all()
        
        matches_created = 0
        for job in jobs:
            # Check if match already exists
            existing_match = db.query(Match).filter(
                Match.resume_id == resume.id,
                Match.job_id == job.id
            ).first()
            
            if existing_match:
                continue
            
            # Calculate match
            match_result = matching_engine.match_resume_to_job(
                resume.parsed_data,
                job.parsed_data
            )
            
            # Create match record
            match = Match(
                resume_id=resume.id,
                job_id=job.id,
                skill_score=match_result['skill_score'],
                experience_score=match_result['experience_score'],
                education_score=match_result['education_score'],
                certification_score=match_result['certification_score'],
                final_score=match_result['final_score'],
                adjusted_score=match_result['final_score'],
                matched_skills=match_result['matched_skills'],
                missing_skills=match_result['missing_skills'],
                explanation=match_result['explanation']
            )
            
            db.add(match)
            matches_created += 1
        
        db.commit()
        return {"message": f"Generated {matches_created} new matches"}
    
    else:  # recruiter
        # Match all candidates to recruiter's jobs
        jobs = db.query(Job).filter(Job.recruiter_id == current_user.id).all()
        if not jobs:
            raise HTTPException(status_code=400, detail="No jobs found. Please create a job first.")
        
        resumes = db.query(Resume).all()
        matches_created = 0
        
        for job in jobs:
            for resume in resumes:
                # Check if match already exists
                existing_match = db.query(Match).filter(
                    Match.resume_id == resume.id,
                    Match.job_id == job.id
                ).first()
                
                if existing_match:
                    continue
                
                # Calculate match
                match_result = matching_engine.match_resume_to_job(
                    resume.parsed_data,
                    job.parsed_data
                )
                
                # Create match record
                match = Match(
                    resume_id=resume.id,
                    job_id=job.id,
                    skill_score=match_result['skill_score'],
                    experience_score=match_result['experience_score'],
                    education_score=match_result['education_score'],
                    certification_score=match_result['certification_score'],
                    final_score=match_result['final_score'],
                    adjusted_score=match_result['final_score'],
                    matched_skills=match_result['matched_skills'],
                    missing_skills=match_result['missing_skills'],
                    explanation=match_result['explanation']
                )
                
                db.add(match)
                matches_created += 1
        
        db.commit()
        return {"message": f"Generated {matches_created} new matches"}

@app.get("/matches", response_model=List[MatchResponse])
def get_matches(
    min_score: float = 0,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get matches for current user"""
    if current_user.user_type == 'candidate':
        # Get candidate's resume
        resume = db.query(Resume).filter(Resume.user_id == current_user.id).first()
        if not resume:
            return []
        
        # Get matches sorted by adjusted score
        matches = db.query(Match).filter(
            Match.resume_id == resume.id,
            Match.adjusted_score >= min_score
        ).order_by(Match.adjusted_score.desc()).limit(limit).all()
        
        # Add job details
        result = []
        for match in matches:
            job = db.query(Job).filter(Job.id == match.job_id).first()
            match_dict = {
                "id": match.id,
                "job_id": match.job_id,
                "resume_id": match.resume_id,
                "job_title": job.title if job else "Unknown",
                "candidate_name": None,
                "final_score": match.final_score,
                "adjusted_score": match.adjusted_score,
                "skill_score": match.skill_score,
                "experience_score": match.experience_score,
                "education_score": match.education_score,
                "matched_skills": match.matched_skills,
                "missing_skills": match.missing_skills,
                "explanation": match.explanation
            }
            result.append(match_dict)
        
        return result
    
    else:  # recruiter
        # Get recruiter's jobs
        jobs = db.query(Job).filter(Job.recruiter_id == current_user.id).all()
        job_ids = [job.id for job in jobs]
        
        # Get matches for these jobs
        matches = db.query(Match).filter(
            Match.job_id.in_(job_ids),
            Match.adjusted_score >= min_score
        ).order_by(Match.adjusted_score.desc()).limit(limit).all()
        
        # Add candidate details
        result = []
        for match in matches:
            resume = db.query(Resume).filter(Resume.id == match.resume_id).first()
            user = db.query(User).filter(User.id == resume.user_id).first() if resume else None
            job = db.query(Job).filter(Job.id == match.job_id).first()
            
            match_dict = {
                "id": match.id,
                "job_id": match.job_id,
                "resume_id": match.resume_id,
                "job_title": job.title if job else "Unknown",
                "candidate_name": user.full_name if user else "Unknown",
                "final_score": match.final_score,
                "adjusted_score": match.adjusted_score,
                "skill_score": match.skill_score,
                "experience_score": match.experience_score,
                "education_score": match.education_score,
                "matched_skills": match.matched_skills,
                "missing_skills": match.missing_skills,
                "explanation": match.explanation
            }
            result.append(match_dict)
        
        return result

# Feedback endpoints
@app.post("/feedback")
def submit_feedback(
    feedback: FeedbackCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit feedback on a match"""
    # Get match
    match = db.query(Match).filter(Match.id == feedback.match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    
    # Determine feedback type
    feedback_type = current_user.user_type
    
    # Calculate feedback weight
    weight = feedback_engine.calculate_feedback_weight(feedback.action, feedback_type)
    
    # Create feedback record
    new_feedback = Feedback(
        user_id=current_user.id,
        match_id=feedback.match_id,
        action=feedback.action,
        feedback_type=feedback_type,
        weight=weight
    )
    
    db.add(new_feedback)
    db.commit()
    
    # Update match score
    new_score = feedback_engine.update_match_score(
        db, feedback.match_id, feedback.action, feedback_type
    )
    
    return {
        "message": "Feedback submitted successfully",
        "new_adjusted_score": new_score
    }

# Report endpoints
@app.get("/reports/match/{match_id}")
def generate_match_report(
    match_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate PDF report for a match"""
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    
    # Get related data
    resume = db.query(Resume).filter(Resume.id == match.resume_id).first()
    job = db.query(Job).filter(Job.id == match.job_id).first()
    user = db.query(User).filter(User.id == resume.user_id).first()
    
    # Prepare data
    match_data = {
        'job_title': job.title,
        'candidate_name': user.full_name,
        'final_score': match.final_score,
        'adjusted_score': match.adjusted_score,
        'skill_score': match.skill_score,
        'experience_score': match.experience_score,
        'education_score': match.education_score,
        'certification_score': match.certification_score,
        'matched_skills': match.matched_skills,
        'missing_skills': match.missing_skills,
        'explanation': match.explanation,
        'match_date': match.created_at.strftime('%B %d, %Y')
    }
    
    # Generate PDF
    pdf_bytes = report_generator.generate_match_report(match_data)
    
    return StreamingResponse(
        iter([pdf_bytes]),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=match_report_{match_id}.pdf"}
    )

# Chatbot endpoints
@app.post("/chatbot", response_model=ChatbotResponse)
def chat(
    request: ChatbotRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Chat with AI assistant"""
    # Get user context
    user_data = {}
    
    if current_user.user_type == 'candidate':
        resume = db.query(Resume).filter(Resume.user_id == current_user.id).first()
        if resume:
            # Get latest match
            match = db.query(Match).filter(Match.resume_id == resume.id).order_by(
                Match.adjusted_score.desc()
            ).first()
            
            if match:
                user_data = {
                    'missing_skills': match.missing_skills,
                    'scores': match.explanation.get('scores', {})
                }
    
    # Get chatbot response
    response = chatbot.get_response(request.message, user_data)
    
    return response

# Analytics endpoints
@app.get("/analytics/feedback")
def get_feedback_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get feedback analytics"""
    if current_user.user_type == 'candidate':
        resume = db.query(Resume).filter(Resume.user_id == current_user.id).first()
        if not resume:
            return {"error": "No resume found"}
        
        stats = feedback_engine.get_aggregated_feedback(db, resume_id=resume.id)
        return stats
    
    else:  # recruiter
        jobs = db.query(Job).filter(Job.recruiter_id == current_user.id).all()
        if not jobs:
            return {"error": "No jobs found"}
        
        all_stats = []
        for job in jobs:
            stats = feedback_engine.get_aggregated_feedback(db, job_id=job.id)
            stats['job_id'] = job.id
            stats['job_title'] = job.title
            all_stats.append(stats)
        
        return all_stats

@app.get("/analytics/feature-importance/{job_id}")
def get_feature_importance(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get feature importance for a job"""
    if current_user.user_type != 'recruiter':
        raise HTTPException(status_code=403, detail="Only recruiters can access this")
    
    job = db.query(Job).filter(Job.id == job_id, Job.recruiter_id == current_user.id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    importance = feedback_engine.get_feature_importance(db, job_id)
    return importance

# Improvement suggestions endpoint
@app.get("/suggestions/improve")
def get_improvement_suggestions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get suggestions to improve match scores"""
    if current_user.user_type != 'candidate':
        raise HTTPException(status_code=403, detail="Only candidates can access this")
    
    resume = db.query(Resume).filter(Resume.user_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=400, detail="No resume found")
    
    # Get top matches
    matches = db.query(Match).filter(Match.resume_id == resume.id).order_by(
        Match.adjusted_score.desc()
    ).limit(5).all()
    
    if not matches:
        return {"suggestions": []}
    
    # Collect all missing skills
    all_missing_skills = {}
    for match in matches:
        job = db.query(Job).filter(Job.id == match.job_id).first()
        for skill in match.missing_skills:
            if skill not in all_missing_skills:
                # Calculate potential lift
                lift = matching_engine.calculate_improvement_lift(
                    match.final_score,
                    resume.parsed_data,
                    job.parsed_data,
                    skill
                )
                all_missing_skills[skill] = lift
    
    # Sort by lift
    sorted_skills = sorted(all_missing_skills.items(), key=lambda x: x[1], reverse=True)
    
    suggestions = []
    for skill, lift in sorted_skills[:10]:
        suggestions.append({
            'skill': skill,
            'projected_lift': lift,
            'recommendation': f"Adding '{skill}' could improve your match scores by {lift:.1f}%"
        })
    
    return {"suggestions": suggestions}

# ATS Resume Checker endpoint
@app.post("/ats-check")
def check_ats_compliance(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Check resume ATS compliance and get improvement suggestions"""
    if current_user.user_type != 'candidate':
        raise HTTPException(status_code=403, detail="Only candidates can access this")
    
    resume = db.query(Resume).filter(Resume.user_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=400, detail="No resume found. Please upload a resume first.")
    
    # Get ATS compliance check
    ats_results = ats_checker.check_ats_compliance(resume.raw_text, resume.parsed_data)
    
    # Generate improvement plan
    improvement_plan = ats_checker.generate_improvement_plan(ats_results)
    
    return {
        'overall_score': ats_results['overall_score'],
        'ats_friendly': ats_results['ats_friendly'],
        'category_scores': ats_results['category_scores'],
        'strengths': ats_results['strengths'],
        'suggestions': ats_results['suggestions'],
        'missing_elements': ats_results['missing_elements'],
        'improvement_plan': improvement_plan
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
