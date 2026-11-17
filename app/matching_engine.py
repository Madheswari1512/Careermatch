import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from typing import Dict, List, Tuple
import json

class MatchingEngine:
    """Pure ML-based matching engine using classical algorithms"""
    
    def __init__(self):
        # Weights for final score calculation
        self.skill_weight = 0.5
        self.experience_weight = 0.2
        self.education_weight = 0.15
        self.certification_weight = 0.15
    
    def calculate_skill_similarity(self, resume_vector: List[float], job_vector: List[float]) -> float:
        """Calculate cosine similarity between TF-IDF vectors"""
        if not resume_vector or not job_vector:
            return 0.0
        
        # Convert to numpy arrays
        resume_arr = np.array(resume_vector).reshape(1, -1)
        job_arr = np.array(job_vector).reshape(1, -1)
        
        # Calculate cosine similarity
        similarity = cosine_similarity(resume_arr, job_arr)[0][0]
        
        # Normalize to 0-1 range (cosine similarity is already -1 to 1, but typically 0 to 1)
        return max(0.0, min(1.0, similarity))
    
    def calculate_skill_overlap(self, resume_skills: List[str], job_skills: List[str]) -> Tuple[float, List[str], List[str]]:
        """Calculate skill overlap percentage and identify matched/missing skills"""
        if not job_skills:
            return 1.0, [], []
        
        resume_skills_set = set(skill.lower() for skill in resume_skills)
        job_skills_set = set(skill.lower() for skill in job_skills)
        
        matched_skills = list(resume_skills_set.intersection(job_skills_set))
        missing_skills = list(job_skills_set - resume_skills_set)
        
        overlap_score = len(matched_skills) / len(job_skills_set) if job_skills_set else 0.0
        
        return overlap_score, matched_skills, missing_skills
    
    def calculate_experience_score(self, candidate_exp: float, required_exp: float) -> float:
        """Calculate experience matching score with smooth penalty"""
        if required_exp == 0:
            return 1.0
        
        if candidate_exp >= required_exp:
            # Candidate meets or exceeds requirement
            return 1.0
        else:
            # Smooth penalty for less experience
            score = candidate_exp / required_exp
            return max(0.0, score)
    
    def calculate_education_score(self, candidate_edu: int, required_edu: int) -> float:
        """Calculate education matching score"""
        if required_edu == 0:
            return 1.0
        
        if candidate_edu >= required_edu:
            return 1.0
        else:
            # Partial credit for lower education
            score = candidate_edu / required_edu
            return max(0.0, score)
    
    def calculate_certification_score(self, candidate_certs: List[str], job_description: str) -> float:
        """Calculate certification relevance score"""
        if not candidate_certs:
            return 0.0
        
        # Simple keyword matching
        job_lower = job_description.lower()
        relevant_certs = 0
        
        for cert in candidate_certs:
            cert_lower = cert.lower()
            # Check if any word from cert appears in job description
            cert_words = cert_lower.split()
            if any(word in job_lower for word in cert_words if len(word) > 3):
                relevant_certs += 1
        
        # Normalize by number of certifications (max score 1.0)
        score = min(1.0, relevant_certs / max(1, len(candidate_certs)))
        return score
    
    def calculate_final_score(self, skill_score: float, exp_score: float, 
                            edu_score: float, cert_score: float) -> float:
        """Calculate weighted final score"""
        final_score = (
            self.skill_weight * skill_score +
            self.experience_weight * exp_score +
            self.education_weight * edu_score +
            self.certification_weight * cert_score
        )
        
        # Normalize to 0-100 scale
        return round(final_score * 100, 2)
    
    def generate_explanation(self, resume_skills: List[str], job_skills: List[str],
                           candidate_exp: float, required_exp: float,
                           candidate_edu: int, required_edu: int,
                           matched_skills: List[str], missing_skills: List[str],
                           skill_score: float, exp_score: float, edu_score: float) -> Dict:
        """Generate explainable recommendation"""
        
        # Calculate gaps
        exp_gap = max(0, required_exp - candidate_exp)
        edu_gap = max(0, required_edu - candidate_edu)
        
        # Skill overlap percentage
        skill_overlap_pct = (len(matched_skills) / len(job_skills) * 100) if job_skills else 0
        
        # Education level names
        edu_levels = {0: 'None', 1: 'Diploma', 2: 'Bachelor', 3: 'Master', 4: 'PhD'}
        
        explanation = {
            'matched_skills': matched_skills,
            'missing_skills': missing_skills,
            'skill_overlap_percentage': round(skill_overlap_pct, 2),
            'experience_gap_years': round(exp_gap, 1),
            'candidate_experience': candidate_exp,
            'required_experience': required_exp,
            'candidate_education': edu_levels.get(candidate_edu, 'Unknown'),
            'required_education': edu_levels.get(required_edu, 'Unknown'),
            'education_gap': edu_gap,
            'scores': {
                'skill_score': round(skill_score * 100, 2),
                'experience_score': round(exp_score * 100, 2),
                'education_score': round(edu_score * 100, 2)
            }
        }
        
        return explanation
    
    def match_resume_to_job(self, resume_data: Dict, job_data: Dict) -> Dict:
        """Main matching function"""
        
        # 1. Calculate skill similarity using TF-IDF vectors
        tfidf_similarity = self.calculate_skill_similarity(
            resume_data.get('tfidf_vector', []),
            job_data.get('tfidf_vector', [])
        )
        
        # 2. Calculate skill overlap
        skill_overlap, matched_skills, missing_skills = self.calculate_skill_overlap(
            resume_data.get('skills', []),
            job_data.get('required_skills', [])
        )
        
        # Combine TF-IDF and skill overlap (weighted average)
        skill_score = 0.6 * tfidf_similarity + 0.4 * skill_overlap
        
        # 3. Calculate experience score
        exp_score = self.calculate_experience_score(
            resume_data.get('experience_years', 0),
            job_data.get('required_experience', 0)
        )
        
        # 4. Calculate education score
        edu_score = self.calculate_education_score(
            resume_data.get('education_level', 0),
            job_data.get('required_education', 0)
        )
        
        # 5. Calculate certification score
        cert_score = self.calculate_certification_score(
            resume_data.get('certifications', []),
            job_data.get('cleaned_text', '')
        )
        
        # 6. Calculate final weighted score
        final_score = self.calculate_final_score(skill_score, exp_score, edu_score, cert_score)
        
        # 7. Generate explanation
        explanation = self.generate_explanation(
            resume_data.get('skills', []),
            job_data.get('required_skills', []),
            resume_data.get('experience_years', 0),
            job_data.get('required_experience', 0),
            resume_data.get('education_level', 0),
            job_data.get('required_education', 0),
            matched_skills,
            missing_skills,
            skill_score,
            exp_score,
            edu_score
        )
        
        return {
            'skill_score': skill_score,
            'experience_score': exp_score,
            'education_score': edu_score,
            'certification_score': cert_score,
            'final_score': final_score,
            'matched_skills': matched_skills,
            'missing_skills': missing_skills,
            'explanation': explanation
        }
    
    def calculate_improvement_lift(self, current_score: float, resume_data: Dict, 
                                  job_data: Dict, added_skill: str) -> float:
        """Calculate projected score lift if a skill is added"""
        # Simulate adding the skill
        simulated_resume = resume_data.copy()
        simulated_resume['skills'] = resume_data.get('skills', []) + [added_skill]
        
        # Recalculate match
        new_match = self.match_resume_to_job(simulated_resume, job_data)
        new_score = new_match['final_score']
        
        # Calculate lift
        lift = new_score - current_score
        return round(lift, 2)
