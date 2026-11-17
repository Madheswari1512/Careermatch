from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder
import numpy as np
from typing import Dict, List, Tuple
import pickle
import os

class CareerChatbot:
    """Simple ML-based intent classifier chatbot"""
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(max_features=50, ngram_range=(1, 2))
        self.classifier = LogisticRegression(random_state=42)
        self.label_encoder = LabelEncoder()
        self.is_trained = False
        
        # Training data
        self.training_data = [
            # show_matches intent
            ("show my matches", "show_matches"),
            ("what are my job matches", "show_matches"),
            ("display matching jobs", "show_matches"),
            ("find jobs for me", "show_matches"),
            ("show me suitable positions", "show_matches"),
            ("what jobs match my profile", "show_matches"),
            ("list my matches", "show_matches"),
            
            # improve_resume intent
            ("how can I improve my resume", "improve_resume"),
            ("what skills should I add", "improve_resume"),
            ("improve my profile", "improve_resume"),
            ("suggestions for my resume", "improve_resume"),
            ("how to get better matches", "improve_resume"),
            ("what am I missing", "improve_resume"),
            ("resume feedback", "improve_resume"),
            
            # explain_score intent
            ("why is my score low", "explain_score"),
            ("explain my match score", "explain_score"),
            ("how is the score calculated", "explain_score"),
            ("why did I get this score", "explain_score"),
            ("what affects my score", "explain_score"),
            ("score breakdown", "explain_score"),
            
            # job_search intent
            ("search for python jobs", "job_search"),
            ("find developer positions", "job_search"),
            ("look for jobs in data science", "job_search"),
            ("search jobs", "job_search"),
            ("find openings", "job_search"),
            
            # greeting intent
            ("hello", "greeting"),
            ("hi", "greeting"),
            ("hey", "greeting"),
            ("good morning", "greeting"),
            
            # help intent
            ("help", "help"),
            ("what can you do", "help"),
            ("how do I use this", "help"),
            ("commands", "help"),
        ]
        
        # Response templates
        self.responses = {
            'show_matches': "I'll show you your top job matches. Let me fetch that for you.",
            'improve_resume': "Based on your profile, here are some suggestions to improve your match scores.",
            'explain_score': "Your match score is calculated based on skills (50%), experience (20%), education (15%), and certifications (15%).",
            'job_search': "I'll search for jobs matching your criteria.",
            'greeting': "Hello! I'm your career assistant. I can help you find job matches, improve your resume, and explain your scores. How can I help you today?",
            'help': "I can help you with:\n- Show job matches\n- Improve your resume\n- Explain match scores\n- Search for specific jobs\n\nJust ask me anything!",
            'unknown': "I'm not sure I understand. I can help you with job matches, resume improvement, score explanations, and job searches. What would you like to know?"
        }
        
        # Train the model
        self.train()
    
    def train(self):
        """Train the intent classifier"""
        texts = [item[0] for item in self.training_data]
        labels = [item[1] for item in self.training_data]
        
        # Vectorize texts
        X = self.vectorizer.fit_transform(texts)
        
        # Encode labels
        y = self.label_encoder.fit_transform(labels)
        
        # Train classifier
        self.classifier.fit(X, y)
        self.is_trained = True
    
    def predict_intent(self, message: str) -> Tuple[str, float]:
        """Predict intent from user message"""
        if not self.is_trained:
            return 'unknown', 0.0
        
        # Vectorize message
        X = self.vectorizer.transform([message.lower()])
        
        # Predict
        prediction = self.classifier.predict(X)[0]
        probabilities = self.classifier.predict_proba(X)[0]
        confidence = float(np.max(probabilities))
        
        # Decode label
        intent = self.label_encoder.inverse_transform([prediction])[0]
        
        return intent, confidence
    
    def get_response(self, message: str, user_data: Dict = None) -> Dict:
        """Get chatbot response"""
        # Predict intent
        intent, confidence = self.predict_intent(message)
        
        # If confidence is too low, return unknown
        if confidence < 0.3:
            intent = 'unknown'
        
        # Get base response
        response_text = self.responses.get(intent, self.responses['unknown'])
        
        # Customize response based on user data
        additional_data = {}
        
        if intent == 'improve_resume' and user_data:
            # Add specific suggestions
            missing_skills = user_data.get('missing_skills', [])
            if missing_skills:
                response_text += f"\n\nConsider adding these skills: {', '.join(missing_skills[:5])}"
                additional_data['suggested_skills'] = missing_skills[:5]
        
        elif intent == 'explain_score' and user_data:
            # Add score breakdown
            scores = user_data.get('scores', {})
            if scores:
                response_text += f"\n\nYour scores:\n"
                response_text += f"- Skills: {scores.get('skill_score', 0):.1f}%\n"
                response_text += f"- Experience: {scores.get('experience_score', 0):.1f}%\n"
                response_text += f"- Education: {scores.get('education_score', 0):.1f}%"
                additional_data['scores'] = scores
        
        return {
            'intent': intent,
            'confidence': confidence,
            'response': response_text,
            'data': additional_data
        }
    
    def save_model(self, path: str = 'chatbot_model.pkl'):
        """Save trained model"""
        model_data = {
            'vectorizer': self.vectorizer,
            'classifier': self.classifier,
            'label_encoder': self.label_encoder
        }
        with open(path, 'wb') as f:
            pickle.dump(model_data, f)
    
    def load_model(self, path: str = 'chatbot_model.pkl'):
        """Load trained model"""
        if os.path.exists(path):
            with open(path, 'rb') as f:
                model_data = pickle.load(f)
            self.vectorizer = model_data['vectorizer']
            self.classifier = model_data['classifier']
            self.label_encoder = model_data['label_encoder']
            self.is_trained = True
