import numpy as np
from scipy.sparse import csr_matrix
from sklearn.decomposition import NMF
from sqlalchemy.orm import Session
from app.models import Match, Feedback
from typing import Dict, List, Tuple

class HybridRecommendationModel:
    """Hybrid recommendation combining content-based and collaborative filtering"""
    
    def __init__(self, alpha: float = 0.7):
        """
        Args:
            alpha: Weight for content-based score (1-alpha for collaborative filtering)
        """
        self.alpha = alpha
        self.nmf_model = None
        self.user_factors = None
        self.item_factors = None
    
    def build_interaction_matrix(self, db: Session) -> Tuple[np.ndarray, Dict, Dict]:
        """Build user-item interaction matrix from feedback"""
        # Get all feedback
        feedbacks = db.query(Feedback).all()
        
        if not feedbacks:
            return np.array([]), {}, {}
        
        # Create mappings
        match_ids = list(set(f.match_id for f in feedbacks))
        user_ids = list(set(f.user_id for f in feedbacks))
        
        match_to_idx = {match_id: idx for idx, match_id in enumerate(match_ids)}
        user_to_idx = {user_id: idx for idx, user_id in enumerate(user_ids)}
        
        # Build matrix
        n_users = len(user_ids)
        n_items = len(match_ids)
        interaction_matrix = np.zeros((n_users, n_items))
        
        # Fill matrix with implicit feedback
        action_values = {
            'hired': 5.0,
            'shortlisted': 3.0,
            'applied': 2.0,
            'rejected': -1.0,
            'ignored': 0.0
        }
        
        for feedback in feedbacks:
            user_idx = user_to_idx[feedback.user_id]
            match_idx = match_to_idx[feedback.match_id]
            value = action_values.get(feedback.action, 0.0)
            interaction_matrix[user_idx, match_idx] = value
        
        return interaction_matrix, user_to_idx, match_to_idx
    
    def train_collaborative_filtering(self, interaction_matrix: np.ndarray, 
                                     n_components: int = 10):
        """Train NMF model for collaborative filtering"""
        if interaction_matrix.size == 0:
            return
        
        # Convert negative values to 0 for NMF
        interaction_matrix_positive = np.maximum(interaction_matrix, 0)
        
        # Train NMF
        self.nmf_model = NMF(n_components=n_components, init='random', random_state=42)
        self.user_factors = self.nmf_model.fit_transform(interaction_matrix_positive)
        self.item_factors = self.nmf_model.components_.T
    
    def get_collaborative_score(self, user_idx: int, match_idx: int) -> float:
        """Get collaborative filtering score for user-match pair"""
        if self.user_factors is None or self.item_factors is None:
            return 0.0
        
        if user_idx >= len(self.user_factors) or match_idx >= len(self.item_factors):
            return 0.0
        
        # Dot product of user and item factors
        score = np.dot(self.user_factors[user_idx], self.item_factors[match_idx])
        
        # Normalize to 0-1 range
        score = max(0.0, min(1.0, score / 5.0))  # Assuming max score is 5
        
        return float(score)
    
    def calculate_hybrid_score(self, content_score: float, cf_score: float) -> float:
        """Combine content-based and collaborative filtering scores"""
        hybrid_score = self.alpha * content_score + (1 - self.alpha) * cf_score
        return hybrid_score
    
    def get_recommendations(self, db: Session, user_id: int, 
                          matches: List[Match], top_k: int = 10) -> List[Dict]:
        """Get hybrid recommendations for a user"""
        # Build and train CF model
        interaction_matrix, user_to_idx, match_to_idx = self.build_interaction_matrix(db)
        
        if interaction_matrix.size > 0:
            self.train_collaborative_filtering(interaction_matrix)
        
        # Get user index
        user_idx = user_to_idx.get(user_id, -1)
        
        # Calculate hybrid scores for all matches
        recommendations = []
        
        for match in matches:
            # Content-based score (normalized to 0-1)
            content_score = match.adjusted_score / 100.0
            
            # Collaborative filtering score
            match_idx = match_to_idx.get(match.id, -1)
            if user_idx >= 0 and match_idx >= 0:
                cf_score = self.get_collaborative_score(user_idx, match_idx)
            else:
                cf_score = 0.0
            
            # Hybrid score
            hybrid_score = self.calculate_hybrid_score(content_score, cf_score)
            
            recommendations.append({
                'match_id': match.id,
                'content_score': content_score,
                'cf_score': cf_score,
                'hybrid_score': hybrid_score,
                'final_score': hybrid_score * 100  # Scale back to 0-100
            })
        
        # Sort by hybrid score
        recommendations.sort(key=lambda x: x['hybrid_score'], reverse=True)
        
        return recommendations[:top_k]
    
    def get_similar_candidates(self, db: Session, resume_id: int, 
                              top_k: int = 5) -> List[int]:
        """Find similar candidates based on collaborative filtering"""
        # Build interaction matrix
        interaction_matrix, user_to_idx, match_to_idx = self.build_interaction_matrix(db)
        
        if interaction_matrix.size == 0:
            return []
        
        # Train CF model
        self.train_collaborative_filtering(interaction_matrix)
        
        # Get all matches for this resume
        matches = db.query(Match).filter(Match.resume_id == resume_id).all()
        
        if not matches:
            return []
        
        # Get item factors for these matches
        match_indices = [match_to_idx.get(m.id, -1) for m in matches if m.id in match_to_idx]
        
        if not match_indices:
            return []
        
        # Average item factors for this candidate
        candidate_vector = np.mean([self.item_factors[idx] for idx in match_indices], axis=0)
        
        # Find similar candidates by comparing with all other item factors
        similarities = []
        for idx in range(len(self.item_factors)):
            if idx not in match_indices:
                similarity = np.dot(candidate_vector, self.item_factors[idx])
                similarities.append((idx, similarity))
        
        # Sort by similarity
        similarities.sort(key=lambda x: x[1], reverse=True)
        
        # Get resume IDs for top similar matches
        idx_to_match = {v: k for k, v in match_to_idx.items()}
        similar_resume_ids = []
        
        for idx, _ in similarities[:top_k]:
            match_id = idx_to_match.get(idx)
            if match_id:
                match = db.query(Match).filter(Match.id == match_id).first()
                if match and match.resume_id != resume_id:
                    similar_resume_ids.append(match.resume_id)
        
        return list(set(similar_resume_ids))[:top_k]
