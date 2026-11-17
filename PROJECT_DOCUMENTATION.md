# CareerMatch - Complete Project Documentation

## 📋 Table of Contents
1. [Project Overview](#project-overview)
2. [System Architecture](#system-architecture)
3. [Algorithm Details](#algorithm-details)
4. [Database Schema](#database-schema)
5. [API Reference](#api-reference)
6. [Frontend Architecture](#frontend-architecture)
7. [ML Models & Techniques](#ml-models--techniques)
8. [Testing & Validation](#testing--validation)
9. [Deployment Guide](#deployment-guide)
10. [Future Enhancements](#future-enhancements)

---

## 1. Project Overview

### 1.1 Purpose
CareerMatch is an AI-driven career and job alignment system that matches candidates with job opportunities using classical Machine Learning and NLP algorithms. Unlike modern systems that rely on LLMs or external AI services, this project implements all intelligence using algorithmic approaches.

### 1.2 Key Features
- **Resume Parsing**: Automated extraction of skills, experience, education from PDF/DOCX
- **Job Analysis**: Intelligent parsing of job descriptions
- **Smart Matching**: Multi-factor scoring algorithm (0-100%)
- **Adaptive Learning**: Feedback-based score adjustment
- **Hybrid Recommendations**: Content-based + Collaborative filtering
- **Explainable AI**: Detailed match explanations
- **PDF Reports**: Professional match reports
- **ML Chatbot**: Intent-based conversational assistant

### 1.3 Technology Stack

**Backend:**
- Python 3.8+
- FastAPI (Web framework)
- SQLAlchemy (ORM)
- PostgreSQL/SQLite (Database)
- JWT (Authentication)

**ML/NLP:**
- Scikit-learn (ML algorithms)
- NLTK (NLP processing)
- Pandas & NumPy (Data processing)
- Levenshtein (Fuzzy matching)

**Document Processing:**
- pdfplumber (PDF extraction)
- docx2txt (DOCX extraction)
- ReportLab (PDF generation)

**Frontend:**
- HTML5
- CSS3 (Bootstrap 5)
- Vanilla JavaScript
- Fetch API

---

## 2. System Architecture

### 2.1 High-Level Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     Frontend Layer                       │
│  (HTML/CSS/JS - User Interface)                         │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP/REST API
┌────────────────────▼────────────────────────────────────┐
│                   API Layer (FastAPI)                    │
│  - Authentication (JWT)                                  │
│  - Request Validation (Pydantic)                        │
│  - Route Handlers                                        │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│                  Business Logic Layer                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │Resume Parser │  │  JD Parser   │  │   Matching   │ │
│  └──────────────┘  └──────────────┘  │    Engine    │ │
│  ┌──────────────┐  ┌──────────────┐  └──────────────┘ │
│  │Hybrid Model  │  │   Feedback   │  ┌──────────────┐ │
│  └──────────────┘  │    Engine    │  │   Chatbot    │ │
│  ┌──────────────┐  └──────────────┘  └──────────────┘ │
│  │Report Gen.   │                                       │
│  └──────────────┘                                       │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│              Data Access Layer (SQLAlchemy)              │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│                Database (PostgreSQL/SQLite)              │
│  - Users, Resumes, Jobs, Matches, Feedback              │
└─────────────────────────────────────────────────────────┘
```

### 2.2 Component Interaction Flow

**Resume Upload Flow:**
```
User → Upload File → API → Resume Parser → NLP Pipeline → 
Feature Extraction → Database Storage → Response
```

**Matching Flow:**
```
Trigger Match → Fetch Resumes & Jobs → Matching Engine →
Calculate Scores → Store Matches → Rank Results → Return
```

**Feedback Flow:**
```
User Feedback → API → Feedback Engine → Calculate Weight →
Update Match Score → Store Feedback → Response
```

---

## 3. Algorithm Details

### 3.1 Resume Parsing Algorithm

**Step 1: Text Extraction**
```python
if file.endswith('.pdf'):
    text = extract_with_pdfplumber()
elif file.endswith('.docx'):
    text = extract_with_docx2txt()
```

**Step 2: Text Cleaning**
```python
text = text.lower()
text = remove_special_characters(text)
text = remove_extra_whitespace(text)
```

**Step 3: Section Detection**
- Uses keyword matching for section headers
- Regex patterns for common section names
- Context-aware content grouping

**Step 4: Skill Extraction**
Three-method approach:
1. **Exact Match**: Direct string matching against taxonomy
2. **Fuzzy Match**: Levenshtein distance (85% threshold)
3. **N-gram Detection**: For multi-word skills

**Step 5: Feature Vector Creation**
- TF-IDF vectorization (100 features, 1-2 grams)
- Binary skill vector (1 if skill present, 0 otherwise)

### 3.2 Matching Algorithm

**Formula:**
```
final_score = 0.5 × skill_score + 
              0.2 × experience_score + 
              0.15 × education_score + 
              0.15 × certification_score
```

**Skill Score Calculation:**
```python
tfidf_similarity = cosine_similarity(resume_vector, job_vector)
skill_overlap = len(matched_skills) / len(required_skills)
skill_score = 0.6 × tfidf_similarity + 0.4 × skill_overlap
```

**Experience Score:**
```python
if candidate_exp >= required_exp:
    exp_score = 1.0
else:
    exp_score = candidate_exp / required_exp
```

**Education Score:**
```python
# Levels: Diploma=1, Bachelor=2, Master=3, PhD=4
if candidate_level >= required_level:
    edu_score = 1.0
else:
    edu_score = candidate_level / required_level
```

### 3.3 Adaptive Learning Algorithm

**Feedback Weight Calculation:**
```python
action_weights = {
    'hired': 0.3,
    'shortlisted': 0.15,
    'applied': 0.1,
    'rejected': -0.1,
    'ignored': -0.05
}

feedback_weight = learning_rate × action_weight
adjusted_score = original_score + feedback_weight
```

**Learning Rates:**
- Recruiter feedback: α = 0.1
- Candidate feedback: β = 0.05

### 3.4 Hybrid Recommendation Algorithm

**Collaborative Filtering (NMF):**
```python
# Build interaction matrix
interaction_matrix[user_idx, item_idx] = action_value

# Matrix factorization
user_factors, item_factors = NMF(n_components=10).fit_transform(matrix)

# Predict score
cf_score = dot(user_factors[u], item_factors[i])
```

**Hybrid Score:**
```python
hybrid_score = α × content_score + (1-α) × cf_score
# Default: α = 0.7
```

---

## 4. Database Schema

### 4.1 Entity Relationship Diagram

```
┌─────────────┐         ┌─────────────┐
│    Users    │         │   Resumes   │
├─────────────┤         ├─────────────┤
│ id (PK)     │────────<│ id (PK)     │
│ email       │    1:N  │ user_id(FK) │
│ password    │         │ filename    │
│ full_name   │         │ skills      │
│ user_type   │         │ experience  │
└─────────────┘         │ education   │
      │                 └─────────────┘
      │                       │
      │ 1:N                   │ 1:N
      │                       │
      ▼                       ▼
┌─────────────┐         ┌─────────────┐
│    Jobs     │         │   Matches   │
├─────────────┤         ├─────────────┤
│ id (PK)     │────────<│ id (PK)     │
│recruiter_id │    1:N  │ resume_id   │
│ title       │         │ job_id      │
│ description │         │ final_score │
│ req_skills  │         │ adj_score   │
└─────────────┘         └─────────────┘
                              │
                              │ 1:N
                              ▼
                        ┌─────────────┐
                        │  Feedback   │
                        ├─────────────┤
                        │ id (PK)     │
                        │ user_id(FK) │
                        │ match_id(FK)│
                        │ action      │
                        │ weight      │
                        └─────────────┘
```

### 4.2 Table Definitions

**Users Table:**
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    email VARCHAR UNIQUE NOT NULL,
    hashed_password VARCHAR NOT NULL,
    full_name VARCHAR NOT NULL,
    user_type VARCHAR NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Resumes Table:**
```sql
CREATE TABLE resumes (
    id INTEGER PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    filename VARCHAR NOT NULL,
    raw_text TEXT,
    parsed_data JSON,
    skills JSON,
    experience_years FLOAT,
    education_level INTEGER,
    certifications JSON,
    tfidf_vector JSON,
    skill_vector JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Jobs Table:**
```sql
CREATE TABLE jobs (
    id INTEGER PRIMARY KEY,
    recruiter_id INTEGER REFERENCES users(id),
    title VARCHAR NOT NULL,
    description TEXT NOT NULL,
    required_skills JSON,
    optional_skills JSON,
    required_experience FLOAT,
    required_education INTEGER,
    parsed_data JSON,
    tfidf_vector JSON,
    skill_vector JSON,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Matches Table:**
```sql
CREATE TABLE matches (
    id INTEGER PRIMARY KEY,
    resume_id INTEGER REFERENCES resumes(id),
    job_id INTEGER REFERENCES jobs(id),
    skill_score FLOAT,
    experience_score FLOAT,
    education_score FLOAT,
    certification_score FLOAT,
    final_score FLOAT,
    adjusted_score FLOAT,
    matched_skills JSON,
    missing_skills JSON,
    explanation JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Feedback Table:**
```sql
CREATE TABLE feedback (
    id INTEGER PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    match_id INTEGER REFERENCES matches(id),
    action VARCHAR NOT NULL,
    feedback_type VARCHAR NOT NULL,
    weight FLOAT DEFAULT 0.0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 5. API Reference

### 5.1 Authentication Endpoints

**POST /register**
- Register new user
- Body: `{email, password, full_name, user_type}`
- Returns: JWT token

**POST /token**
- Login user
- Body: Form data with username & password
- Returns: JWT token

**GET /users/me**
- Get current user info
- Headers: Authorization Bearer token
- Returns: User object

### 5.2 Resume Endpoints

**POST /resumes/upload**
- Upload and parse resume
- Headers: Authorization Bearer token
- Body: Multipart form with file
- Returns: Parsed resume data

**GET /resumes/me**
- Get user's resumes
- Headers: Authorization Bearer token
- Returns: Array of resumes

### 5.3 Job Endpoints

**POST /jobs**
- Create job posting
- Headers: Authorization Bearer token
- Body: `{title, description}`
- Returns: Job object with parsed data

**GET /jobs**
- List all active jobs
- Query: skip, limit
- Returns: Array of jobs

**GET /jobs/me**
- Get recruiter's jobs
- Headers: Authorization Bearer token
- Returns: Array of jobs

### 5.4 Matching Endpoints

**POST /matches/generate**
- Generate matches for user
- Headers: Authorization Bearer token
- Returns: Success message with count

**GET /matches**
- Get matches for user
- Query: min_score, limit
- Headers: Authorization Bearer token
- Returns: Array of matches

### 5.5 Feedback Endpoints

**POST /feedback**
- Submit feedback on match
- Headers: Authorization Bearer token
- Body: `{match_id, action}`
- Returns: New adjusted score

### 5.6 Report Endpoints

**GET /reports/match/{match_id}**
- Generate PDF report
- Headers: Authorization Bearer token
- Returns: PDF file

### 5.7 Analytics Endpoints

**GET /analytics/feedback**
- Get feedback statistics
- Headers: Authorization Bearer token
- Returns: Aggregated feedback data

**GET /analytics/feature-importance/{job_id}**
- Get feature importance for job
- Headers: Authorization Bearer token
- Returns: Feature importance scores

### 5.8 Suggestion Endpoints

**GET /suggestions/improve**
- Get improvement suggestions
- Headers: Authorization Bearer token
- Returns: Array of skill suggestions with projected lift

### 5.9 Chatbot Endpoints

**POST /chatbot**
- Chat with AI assistant
- Headers: Authorization Bearer token
- Body: `{message, user_id}`
- Returns: Intent, response, and data

---

## 6. Frontend Architecture

### 6.1 Page Structure
- Single Page Application (SPA)
- Dynamic content loading
- State management via localStorage
- Token-based authentication

### 6.2 Key Functions
- `handleLogin()`: User authentication
- `handleRegister()`: User registration
- `handleResumeUpload()`: File upload
- `generateMatches()`: Trigger matching
- `viewMatches()`: Display results
- `submitFeedback()`: Send feedback
- `downloadReport()`: Get PDF report

### 6.3 UI Components
- Landing page
- Login/Register forms
- Candidate dashboard
- Recruiter dashboard
- Match display cards
- Chatbot interface

---

## 7. ML Models & Techniques

### 7.1 NLP Techniques
- **Tokenization**: NLTK word_tokenize
- **Lemmatization**: WordNet Lemmatizer
- **Stopword Removal**: NLTK stopwords
- **TF-IDF**: Scikit-learn TfidfVectorizer
- **Cosine Similarity**: Sklearn metrics

### 7.2 ML Models
- **Logistic Regression**: Chatbot intent classification
- **NMF**: Collaborative filtering
- **Fuzzy Matching**: Levenshtein distance

### 7.3 Feature Engineering
- TF-IDF vectors (100 features)
- Binary skill vectors
- Numeric experience features
- Encoded education levels

---

## 8. Testing & Validation

### 8.1 Automated Testing
Run `python test_api.py` to test:
- User registration
- Login
- Resume upload
- Job creation
- Match generation
- Feedback system
- Chatbot
- Suggestions

### 8.2 Manual Testing
1. Register users (candidate & recruiter)
2. Upload sample resume
3. Post sample job
4. Generate matches
5. Verify scores
6. Submit feedback
7. Check score adjustment
8. Download reports

### 8.3 Validation Metrics
- Parsing accuracy
- Match score distribution
- Feedback impact
- Response times
- API success rates

---

## 9. Deployment Guide

### 9.1 Development
```bash
python -m uvicorn app.main:app --reload
```

### 9.2 Production
```bash
# Using Gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker

# Using Docker
docker build -t careermatch .
docker run -p 8000:8000 careermatch
```

### 9.3 Environment Variables
```
DATABASE_URL=postgresql://user:pass@host/db
SECRET_KEY=your-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

---

## 10. Future Enhancements

### 10.1 Technical
- WebSocket real-time notifications
- Redis caching
- Elasticsearch for search
- Celery for async tasks
- Docker containerization

### 10.2 Features
- Video resume support
- Interview scheduling
- Skill assessments
- Salary prediction
- Location-based matching
- Company profiles
- Advanced analytics dashboard

### 10.3 ML Improvements
- Deep learning for resume parsing
- Transformer models for semantic matching
- Reinforcement learning for ranking
- Multi-modal learning (text + images)

---

## Conclusion

CareerMatch demonstrates a complete implementation of an AI-driven career matching system using classical ML and NLP techniques. The project showcases full-stack development, algorithm design, database management, and practical ML applications without relying on external AI services.

Perfect for academic submission, portfolio projects, or as a foundation for a production system.
