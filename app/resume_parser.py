import re
import json
import pdfplumber
import docx2txt
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
from sklearn.feature_extraction.text import TfidfVectorizer
import Levenshtein
from typing import Dict, List, Tuple
import numpy as np

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')
try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet')

class ResumeParser:
    def __init__(self):
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
        
        # Predefined skill taxonomy
        self.skill_taxonomy = [
            # Programming Languages
            'python', 'java', 'javascript', 'c++', 'c#', 'ruby', 'php', 'swift', 'kotlin',
            'go', 'rust', 'typescript', 'scala', 'r', 'matlab', 'perl', 'sql',
            # Web Technologies
            'html', 'css', 'react', 'angular', 'vue', 'nodejs', 'express', 'django',
            'flask', 'fastapi', 'spring', 'asp.net', 'jquery', 'bootstrap', 'tailwind',
            # Databases
            'mysql', 'postgresql', 'mongodb', 'redis', 'oracle', 'sqlite', 'cassandra',
            'dynamodb', 'elasticsearch', 'neo4j',
            # Cloud & DevOps
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'gitlab', 'github',
            'terraform', 'ansible', 'ci/cd', 'linux', 'unix',
            # Data Science & ML
            'machine learning', 'deep learning', 'nlp', 'computer vision', 'tensorflow',
            'pytorch', 'keras', 'scikit-learn', 'pandas', 'numpy', 'matplotlib', 'seaborn',
            'data analysis', 'data visualization', 'statistics', 'big data', 'hadoop', 'spark',
            # Tools & Others
            'git', 'jira', 'agile', 'scrum', 'rest api', 'graphql', 'microservices',
            'testing', 'junit', 'pytest', 'selenium', 'postman', 'swagger',
            # Soft Skills
            'communication', 'leadership', 'teamwork', 'problem solving', 'critical thinking',
            'project management', 'time management', 'analytical skills'
        ]
        
        # Section keywords
        self.section_keywords = {
            'skills': ['skills', 'technical skills', 'core competencies', 'expertise', 'technologies'],
            'education': ['education', 'academic', 'qualification', 'degree', 'university', 'college'],
            'experience': ['experience', 'work history', 'employment', 'professional experience', 'career'],
            'projects': ['projects', 'personal projects', 'academic projects'],
            'certifications': ['certifications', 'certificates', 'licenses', 'credentials']
        }
        
        # Education levels
        self.education_keywords = {
            'phd': 4, 'doctorate': 4, 'ph.d': 4,
            'master': 3, 'msc': 3, 'mba': 3, 'ms': 3, 'm.s': 3, 'm.tech': 3,
            'bachelor': 2, 'bsc': 2, 'btech': 2, 'be': 2, 'b.e': 2, 'b.tech': 2, 'ba': 2, 'bs': 2,
            'diploma': 1, 'associate': 1
        }
    
    def extract_text(self, file_path: str) -> str:
        """Extract text from PDF or DOCX"""
        if file_path.endswith('.pdf'):
            return self._extract_from_pdf(file_path)
        elif file_path.endswith('.docx'):
            return docx2txt.process(file_path)
        else:
            raise ValueError("Unsupported file format. Use PDF or DOCX.")
    
    def _extract_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF using pdfplumber"""
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
        return text
    
    def clean_text(self, text: str) -> str:
        """Clean and preprocess text"""
        # Lowercase
        text = text.lower()
        # Remove special characters but keep spaces
        text = re.sub(r'[^a-z0-9\s\.\+\#]', ' ', text)
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def tokenize_and_lemmatize(self, text: str) -> List[str]:
        """Tokenize and lemmatize text"""
        tokens = word_tokenize(text)
        # Remove stopwords and lemmatize
        tokens = [self.lemmatizer.lemmatize(token) for token in tokens 
                 if token not in self.stop_words and len(token) > 2]
        return tokens
    
    def detect_sections(self, text: str) -> Dict[str, str]:
        """Detect different sections in resume using rule-based approach"""
        sections = {}
        lines = text.split('\n')
        current_section = 'other'
        section_content = {key: [] for key in self.section_keywords.keys()}
        section_content['other'] = []
        
        for line in lines:
            line_lower = line.lower().strip()
            
            # Check if line is a section header
            section_found = False
            for section_name, keywords in self.section_keywords.items():
                if any(keyword in line_lower for keyword in keywords):
                    current_section = section_name
                    section_found = True
                    break
            
            if not section_found and line.strip():
                section_content[current_section].append(line)
        
        # Join content
        for section, content in section_content.items():
            sections[section] = '\n'.join(content)
        
        return sections
    
    def extract_skills(self, text: str) -> List[str]:
        """Extract skills using exact match, fuzzy match, and n-grams"""
        text_lower = text.lower()
        extracted_skills = set()
        
        # Exact match
        for skill in self.skill_taxonomy:
            if skill in text_lower:
                extracted_skills.add(skill)
        
        # Fuzzy matching with Levenshtein distance
        words = text_lower.split()
        for word in words:
            if len(word) < 3:
                continue
            for skill in self.skill_taxonomy:
                if len(skill.split()) == 1:  # Single word skills
                    distance = Levenshtein.distance(word, skill)
                    similarity = 1 - (distance / max(len(word), len(skill)))
                    if similarity > 0.85:  # 85% similarity threshold
                        extracted_skills.add(skill)
        
        # N-gram detection for multi-word skills
        for n in [2, 3]:
            ngrams = self._get_ngrams(words, n)
            for ngram in ngrams:
                ngram_text = ' '.join(ngram)
                for skill in self.skill_taxonomy:
                    if len(skill.split()) == n and skill == ngram_text:
                        extracted_skills.add(skill)
        
        return list(extracted_skills)
    
    def _get_ngrams(self, words: List[str], n: int) -> List[Tuple]:
        """Generate n-grams from word list"""
        return [tuple(words[i:i+n]) for i in range(len(words)-n+1)]
    
    def extract_experience(self, text: str) -> float:
        """Extract years of experience using regex"""
        patterns = [
            r'(\d+)\+?\s*(?:years?|yrs?)(?:\s+of)?\s+(?:experience|exp)',
            r'experience[:\s]+(\d+)\+?\s*(?:years?|yrs?)',
            r'(\d+)\+?\s*(?:years?|yrs?)\s+(?:in|of|as)',
        ]
        
        text_lower = text.lower()
        max_years = 0.0
        
        for pattern in patterns:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                years = float(match)
                max_years = max(max_years, years)
        
        return max_years
    
    def extract_education(self, text: str) -> int:
        """Extract education level"""
        text_lower = text.lower()
        max_level = 0
        
        for keyword, level in self.education_keywords.items():
            if keyword in text_lower:
                max_level = max(max_level, level)
        
        return max_level
    
    def extract_certifications(self, sections: Dict[str, str]) -> List[str]:
        """Extract certifications from text"""
        cert_text = sections.get('certifications', '')
        if not cert_text:
            return []
        
        # Split by newlines and filter empty
        certs = [line.strip() for line in cert_text.split('\n') if line.strip()]
        return certs[:10]  # Limit to 10 certifications
    
    def create_tfidf_vector(self, text: str, vectorizer: TfidfVectorizer = None) -> Tuple[List[float], TfidfVectorizer]:
        """Create TF-IDF vector representation"""
        if vectorizer is None:
            vectorizer = TfidfVectorizer(max_features=100, ngram_range=(1, 2))
            vector = vectorizer.fit_transform([text]).toarray()[0]
        else:
            vector = vectorizer.transform([text]).toarray()[0]
        
        return vector.tolist(), vectorizer
    
    def create_skill_vector(self, extracted_skills: List[str]) -> List[int]:
        """Create binary skill vector"""
        vector = [1 if skill in extracted_skills else 0 for skill in self.skill_taxonomy]
        return vector
    
    def parse_resume(self, file_path: str) -> Dict:
        """Main parsing pipeline"""
        # Step 1: Extract text
        raw_text = self.extract_text(file_path)
        
        # Step 2: Clean text
        cleaned_text = self.clean_text(raw_text)
        
        # Step 3: Detect sections
        sections = self.detect_sections(raw_text)
        
        # Step 4: Extract skills
        skills = self.extract_skills(cleaned_text)
        
        # Step 5: Extract experience
        experience_years = self.extract_experience(cleaned_text)
        
        # Step 6: Extract education
        education_level = self.extract_education(cleaned_text)
        
        # Step 7: Extract certifications
        certifications = self.extract_certifications(sections)
        
        # Step 8: Create feature vectors
        tfidf_vector, _ = self.create_tfidf_vector(cleaned_text)
        skill_vector = self.create_skill_vector(skills)
        
        return {
            'raw_text': raw_text,
            'cleaned_text': cleaned_text,
            'sections': sections,
            'skills': skills,
            'experience_years': experience_years,
            'education_level': education_level,
            'certifications': certifications,
            'tfidf_vector': tfidf_vector,
            'skill_vector': skill_vector
        }
