import re
from typing import Dict, List
from app.resume_parser import ResumeParser

class JobDescriptionParser(ResumeParser):
    """Parse job descriptions using same NLP pipeline as resume parser"""
    
    def __init__(self):
        super().__init__()
        
        # Keywords to identify required vs optional skills
        self.required_keywords = ['required', 'must have', 'mandatory', 'essential', 'necessary']
        self.optional_keywords = ['preferred', 'nice to have', 'optional', 'plus', 'bonus']
    
    def parse_job_description(self, description: str) -> Dict:
        """Parse job description text"""
        # Clean text
        cleaned_text = self.clean_text(description)
        
        # Extract all skills
        all_skills = self.extract_skills(cleaned_text)
        
        # Separate required and optional skills
        required_skills, optional_skills = self._separate_skills(description, all_skills)
        
        # Extract required experience
        required_experience = self.extract_experience(cleaned_text)
        
        # Extract required education
        required_education = self.extract_education(cleaned_text)
        
        # Extract job role/title
        job_role = self._extract_job_role(description)
        
        # Create feature vectors
        tfidf_vector, _ = self.create_tfidf_vector(cleaned_text)
        skill_vector = self.create_skill_vector(all_skills)
        
        return {
            'cleaned_text': cleaned_text,
            'required_skills': required_skills,
            'optional_skills': optional_skills,
            'all_skills': all_skills,
            'required_experience': required_experience,
            'required_education': required_education,
            'job_role': job_role,
            'tfidf_vector': tfidf_vector,
            'skill_vector': skill_vector
        }
    
    def _separate_skills(self, text: str, all_skills: List[str]) -> tuple:
        """Separate skills into required and optional based on context"""
        text_lower = text.lower()
        required_skills = []
        optional_skills = []
        
        # Split text into sections
        lines = text.split('\n')
        current_category = 'required'  # Default to required
        
        for line in lines:
            line_lower = line.lower()
            
            # Check if line indicates required skills
            if any(keyword in line_lower for keyword in self.required_keywords):
                current_category = 'required'
            # Check if line indicates optional skills
            elif any(keyword in line_lower for keyword in self.optional_keywords):
                current_category = 'optional'
            
            # Extract skills from this line
            for skill in all_skills:
                if skill in line_lower:
                    if current_category == 'required' and skill not in required_skills:
                        required_skills.append(skill)
                    elif current_category == 'optional' and skill not in optional_skills:
                        optional_skills.append(skill)
        
        # If no separation found, treat all as required
        if not required_skills and not optional_skills:
            required_skills = all_skills
        
        # Remove duplicates
        required_skills = list(set(required_skills))
        optional_skills = list(set(optional_skills) - set(required_skills))
        
        return required_skills, optional_skills
    
    def _extract_job_role(self, text: str) -> str:
        """Extract job role/title from description"""
        # Common job title patterns
        patterns = [
            r'(?:position|role|title)[:\s]+([^\n]+)',
            r'^([^\n]+(?:engineer|developer|analyst|manager|scientist|architect))',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match:
                return match.group(1).strip()
        
        # Return first line as fallback
        first_line = text.split('\n')[0].strip()
        return first_line[:100] if first_line else "Unknown Role"
