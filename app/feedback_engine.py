from sqlalchemy.orm import Session
from app.models import Feedback, Match
from typing import Dict
import numpy as np

class FeedbackEngine:
    """Adaptive learning engine using feedback to adjust rankings"""
    
    def __init__(self):
        # Learning rates
        self.alpha = 0.1  # Recruiter feedback weight
        self.beta = 0.05  # Candidate feedback weight
        
        # Action weights
        self.action_weights = {
            'hired': 0.3,
            'shortlisted': 0.15,
            'applied': 0.1,
            'rejected': -0.1,
            'ignored': -0.05
        }
    
    def calculate_feedback_weight(self, action: str, feedback_type: str) -> float:
        """Calculate weight adjustment based on feedback action"""
        base_weight = self.action_weights.get(action, 0.0)
        
        # Apply learning rate based on feedback type
        if feedback_type == 'recruiter':
            return self.alpha * base_weight
        elif feedback_type == 'candidate':
            return self.beta * base_weight
        else:
            return 0.0
    
    def update_match_score(self, db: Session, match_id: int, action: str, 
                          feedback_type: str) -> float:
        """Update match score based on feedback"""
        # Get the match
        match = db.query(Match).filter(Match.id == match_id).first()
        if not match:
            return 0.0
        
        # Calculate feedback weight
        feedback_weight = self.calculate_feedback_weight(action, feedback_type)
        
        # Update adjusted score
        # adjusted_score = original_score + cumulative_feedback_weights
        new_adjusted_score = match.adjusted_score + feedback_weight
        
        # Clamp between 0 and 100
        new_adjusted_score = max(0.0, min(100.0, new_adjusted_score))
        
        match.adjusted_score = new_adjusted_score
        db.commit()
        
        return new_adjusted_score
    
    def get_aggregated_feedback(self, db: Session, resume_id: int = None, 
                               job_id: int = None) -> Dict:
        """Get aggregated feedback statistics"""
        query = db.query(Feedback)
        
        if resume_id:
            query = query.join(Match).filter(Match.resume_id == resume_id)
        if job_id:
            query = query.join(Match).filter(Match.job_id == job_id)
        
        feedbacks = query.all()
        
        if not feedbacks:
            return {
                'total_feedback': 0,
                'positive_feedback': 0,
                'negative_feedback': 0,
                'avg_weight': 0.0
            }
        
        positive_actions = ['hired', 'shortlisted', 'applied']
        negative_actions = ['rejected', 'ignored']
        
        positive_count = sum(1 for f in feedbacks if f.action in positive_actions)
        negative_count = sum(1 for f in feedbacks if f.action in negative_actions)
        avg_weight = np.mean([f.weight for f in feedbacks])
        
        return {
            'total_feedback': len(feedbacks),
            'positive_feedback': positive_count,
            'negative_feedback': negative_count,
            'avg_weight': float(avg_weight)
        }
    
    def get_feature_importance(self, db: Session, job_id: int) -> Dict:
        """Analyze which features lead to positive outcomes"""
        # Get all matches for this job with feedback
        matches = db.query(Match).filter(Match.job_id == job_id).all()
        
        if not matches:
            return {}
        
        # Get feedback for these matches
        match_ids = [m.id for m in matches]
        feedbacks = db.query(Feedback).filter(Feedback.match_id.in_(match_ids)).all()
        
        # Create feedback map
        feedback_map = {f.match_id: f for f in feedbacks}
        
        # Analyze correlations
        hired_matches = []
        rejected_matches = []
        
        for match in matches:
            feedback = feedback_map.get(match.id)
            if feedback:
                if feedback.action == 'hired':
                    hired_matches.append(match)
                elif feedback.action == 'rejected':
                    rejected_matches.append(match)
        
        # Calculate average scores for hired vs rejected
        if hired_matches:
            avg_hired_skill = np.mean([m.skill_score for m in hired_matches])
            avg_hired_exp = np.mean([m.experience_score for m in hired_matches])
            avg_hired_edu = np.mean([m.education_score for m in hired_matches])
        else:
            avg_hired_skill = avg_hired_exp = avg_hired_edu = 0
        
        if rejected_matches:
            avg_rejected_skill = np.mean([m.skill_score for m in rejected_matches])
            avg_rejected_exp = np.mean([m.experience_score for m in rejected_matches])
            avg_rejected_edu = np.mean([m.education_score for m in rejected_matches])
        else:
            avg_rejected_skill = avg_rejected_exp = avg_rejected_edu = 0
        
        return {
            'skill_importance': float(avg_hired_skill - avg_rejected_skill),
            'experience_importance': float(avg_hired_exp - avg_rejected_exp),
            'education_importance': float(avg_hired_edu - avg_rejected_edu),
            'hired_count': len(hired_matches),
            'rejected_count': len(rejected_matches)
        }
