"""
ATS Resume Checker Module
Analyzes resume against ATS best practices and provides score with suggestions
"""

import re
from typing import Dict, List, Tuple
import nltk
from collections import Counter

class ATSChecker:
    """
    Checks resume compliance with ATS (Applicant Tracking System) standards
    Uses rule-based analysis - no LLMs
    """
    
    def __init__(self):
        # ATS-friendly section headers
        self.standard_sections = {
            'contact': ['contact', 'personal information', 'contact information'],
            'summary': ['summary', 'professional summary', 'objective', 'profile'],
            'experience': ['experience', 'work experience', 'employment history', 'professional experience'],
            'education': ['education', 'academic background', 'qualifications'],
            'skills': ['skills', 'technical skills', 'core competencies', 'expertise'],
            'certifications': ['certifications', 'certificates', 'licenses'],
            'projects': ['projects', 'key projects']
        }
        
        # Common ATS-unfriendly elements
        self.problematic_elements = [
            'tables', 'text boxes', 'headers', 'footers', 'images', 
            'graphics', 'charts', 'columns', 'special characters'
        ]
        
        # Important keywords categories
        self.keyword_categories = {
            'action_verbs': [
                'achieved', 'managed', 'led', 'developed', 'created', 'implemented',
                'designed', 'built', 'improved', 'increased', 'reduced', 'optimized',
                'coordinated', 'executed', 'delivered', 'analyzed', 'established'
            ],
            'technical_skills': [
                'python', 'java', 'javascript', 'sql', 'aws', 'docker', 'kubernetes',
                'react', 'angular', 'node.js', 'machine learning', 'data analysis',
                'agile', 'scrum', 'git', 'ci/cd', 'api', 'rest', 'microservices'
            ]
        }
    
    def check_ats_compliance(self, resume_text: str, parsed_data: Dict) -> Dict:
        """
        Main function to check ATS compliance
        Returns score and detailed suggestions
        """
        results = {
            'overall_score': 0,
            'category_scores': {},
            'suggestions': [],
            'strengths': [],
            'missing_elements': [],
            'ats_friendly': True
        }
        
        # Category weights
        weights = {
            'formatting': 0.25,
            'sections': 0.20,
            'keywords': 0.20,
            'content_quality': 0.15,
            'contact_info': 0.10,
            'length': 0.10
        }
        
        # Check each category
        formatting_score, formatting_feedback = self._check_formatting(resume_text)
        sections_score, sections_feedback = self._check_sections(parsed_data)
        keywords_score, keywords_feedback = self._check_keywords(resume_text, parsed_data)
        content_score, content_feedback = self._check_content_quality(resume_text, parsed_data)
        contact_score, contact_feedback = self._check_contact_info(parsed_data)
        length_score, length_feedback = self._check_length(resume_text)
        
        # Store category scores
        results['category_scores'] = {
            'formatting': formatting_score,
            'sections': sections_score,
            'keywords': keywords_score,
            'content_quality': content_score,
            'contact_info': contact_score,
            'length': length_score
        }
        
        # Calculate weighted overall score
        overall = (
            formatting_score * weights['formatting'] +
            sections_score * weights['sections'] +
            keywords_score * weights['keywords'] +
            content_score * weights['content_quality'] +
            contact_score * weights['contact_info'] +
            length_score * weights['length']
        )
        
        results['overall_score'] = round(overall, 1)
        
        # Collect all feedback
        all_feedback = (
            formatting_feedback + sections_feedback + keywords_feedback +
            content_feedback + contact_feedback + length_feedback
        )
        
        # Separate strengths and suggestions
        for item in all_feedback:
            if item['type'] == 'strength':
                results['strengths'].append(item['message'])
            elif item['type'] == 'suggestion':
                results['suggestions'].append(item['message'])
            elif item['type'] == 'missing':
                results['missing_elements'].append(item['message'])
        
        # Determine if ATS friendly (score >= 70)
        results['ats_friendly'] = results['overall_score'] >= 70
        
        return results
    
    def _check_formatting(self, text: str) -> Tuple[float, List[Dict]]:
        """Check formatting compliance"""
        score = 100
        feedback = []
        
        # Check for special characters that might confuse ATS
        special_chars = re.findall(r'[^\w\s\-\.\,\(\)\:\;\@\#\+\/]', text)
        if len(special_chars) > 20:
            score -= 15
            feedback.append({
                'type': 'suggestion',
                'message': 'Reduce special characters - ATS may not parse them correctly'
            })
        else:
            feedback.append({
                'type': 'strength',
                'message': 'Good use of standard characters'
            })
        
        # Check for excessive formatting indicators
        if text.count('*') > 10 or text.count('_') > 10:
            score -= 10
            feedback.append({
                'type': 'suggestion',
                'message': 'Avoid excessive bullet points or underscores - use simple formatting'
            })
        
        # Check for proper spacing
        lines = text.split('\n')
        empty_lines = sum(1 for line in lines if line.strip() == '')
        if empty_lines / len(lines) > 0.3:
            score -= 10
            feedback.append({
                'type': 'suggestion',
                'message': 'Too many empty lines - keep formatting clean and compact'
            })
        
        return max(score, 0), feedback
    
    def _check_sections(self, parsed_data: Dict) -> Tuple[float, List[Dict]]:
        """Check for essential sections"""
        score = 0
        feedback = []
        required_sections = ['skills', 'experience', 'education']
        
        # Check required sections
        for section in required_sections:
            if parsed_data.get(section):
                score += 30
                feedback.append({
                    'type': 'strength',
                    'message': f'{section.title()} section found'
                })
            else:
                feedback.append({
                    'type': 'missing',
                    'message': f'Add {section.title()} section - required by most ATS'
                })
        
        # Bonus for optional sections
        if parsed_data.get('certifications'):
            score += 5
            feedback.append({
                'type': 'strength',
                'message': 'Certifications section adds value'
            })
        
        if parsed_data.get('projects'):
            score += 5
            feedback.append({
                'type': 'strength',
                'message': 'Projects section demonstrates experience'
            })
        
        return min(score, 100), feedback
    
    def _check_keywords(self, text: str, parsed_data: Dict) -> Tuple[float, List[Dict]]:
        """Check for important keywords"""
        score = 0
        feedback = []
        text_lower = text.lower()
        
        # Check action verbs
        action_verbs_found = [
            verb for verb in self.keyword_categories['action_verbs']
            if verb in text_lower
        ]
        
        if len(action_verbs_found) >= 8:
            score += 50
            feedback.append({
                'type': 'strength',
                'message': f'Strong use of action verbs ({len(action_verbs_found)} found)'
            })
        elif len(action_verbs_found) >= 4:
            score += 30
            feedback.append({
                'type': 'suggestion',
                'message': f'Add more action verbs (found {len(action_verbs_found)}, aim for 8+)'
            })
        else:
            score += 10
            feedback.append({
                'type': 'suggestion',
                'message': 'Use more action verbs: achieved, managed, led, developed, etc.'
            })
        
        # Check technical skills
        skills = parsed_data.get('skills', [])
        if len(skills) >= 10:
            score += 50
            feedback.append({
                'type': 'strength',
                'message': f'Good number of skills listed ({len(skills)})'
            })
        elif len(skills) >= 5:
            score += 30
            feedback.append({
                'type': 'suggestion',
                'message': f'Add more relevant skills (found {len(skills)}, aim for 10+)'
            })
        else:
            score += 10
            feedback.append({
                'type': 'suggestion',
                'message': 'List more technical and soft skills (aim for 10-15)'
            })
        
        return min(score, 100), feedback
    
    def _check_content_quality(self, text: str, parsed_data: Dict) -> Tuple[float, List[Dict]]:
        """Check content quality"""
        score = 100
        feedback = []
        
        # Check for quantifiable achievements
        numbers = re.findall(r'\d+%|\d+\+|\$\d+|\d+ years?', text.lower())
        if len(numbers) >= 5:
            feedback.append({
                'type': 'strength',
                'message': 'Good use of quantifiable achievements'
            })
        else:
            score -= 20
            feedback.append({
                'type': 'suggestion',
                'message': 'Add more quantifiable achievements (numbers, percentages, metrics)'
            })
        
        # Check experience descriptions
        experience = parsed_data.get('experience', [])
        if experience:
            avg_length = sum(len(exp.get('description', '')) for exp in experience) / len(experience)
            if avg_length < 50:
                score -= 15
                feedback.append({
                    'type': 'suggestion',
                    'message': 'Expand experience descriptions with more details and achievements'
                })
            else:
                feedback.append({
                    'type': 'strength',
                    'message': 'Experience descriptions are detailed'
                })
        
        # Check for buzzwords without context
        buzzwords = ['team player', 'hard worker', 'detail-oriented', 'self-motivated']
        buzzword_count = sum(1 for word in buzzwords if word in text.lower())
        if buzzword_count > 3:
            score -= 10
            feedback.append({
                'type': 'suggestion',
                'message': 'Replace generic buzzwords with specific achievements'
            })
        
        return max(score, 0), feedback
    
    def _check_contact_info(self, parsed_data: Dict) -> Tuple[float, List[Dict]]:
        """Check contact information"""
        score = 0
        feedback = []
        
        contact = parsed_data.get('contact_info', {})
        
        if contact.get('email'):
            score += 40
            feedback.append({
                'type': 'strength',
                'message': 'Email address found'
            })
        else:
            feedback.append({
                'type': 'missing',
                'message': 'Add email address at the top of resume'
            })
        
        if contact.get('phone'):
            score += 30
            feedback.append({
                'type': 'strength',
                'message': 'Phone number found'
            })
        else:
            feedback.append({
                'type': 'missing',
                'message': 'Add phone number for easy contact'
            })
        
        if contact.get('linkedin') or 'linkedin' in str(contact).lower():
            score += 15
            feedback.append({
                'type': 'strength',
                'message': 'LinkedIn profile included'
            })
        
        if contact.get('github') or 'github' in str(contact).lower():
            score += 15
            feedback.append({
                'type': 'strength',
                'message': 'GitHub profile included (great for tech roles)'
            })
        
        return min(score, 100), feedback
    
    def _check_length(self, text: str) -> Tuple[float, List[Dict]]:
        """Check resume length"""
        score = 100
        feedback = []
        
        word_count = len(text.split())
        
        if 400 <= word_count <= 800:
            feedback.append({
                'type': 'strength',
                'message': f'Optimal length ({word_count} words) - fits 1-2 pages'
            })
        elif word_count < 300:
            score -= 30
            feedback.append({
                'type': 'suggestion',
                'message': f'Resume is too short ({word_count} words) - add more details'
            })
        elif word_count > 1000:
            score -= 20
            feedback.append({
                'type': 'suggestion',
                'message': f'Resume is too long ({word_count} words) - keep it concise (1-2 pages)'
            })
        else:
            score -= 10
            feedback.append({
                'type': 'suggestion',
                'message': f'Length is acceptable ({word_count} words) but could be optimized'
            })
        
        return max(score, 0), feedback
    
    def generate_improvement_plan(self, results: Dict) -> List[Dict]:
        """
        Generate prioritized improvement plan to reach 100%
        """
        improvements = []
        
        # Prioritize by category score
        for category, score in results['category_scores'].items():
            if score < 100:
                potential_gain = 100 - score
                improvements.append({
                    'category': category.replace('_', ' ').title(),
                    'current_score': score,
                    'potential_gain': potential_gain,
                    'priority': 'High' if potential_gain > 30 else 'Medium' if potential_gain > 15 else 'Low'
                })
        
        # Sort by potential gain
        improvements.sort(key=lambda x: x['potential_gain'], reverse=True)
        
        return improvements
