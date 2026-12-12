# CareerMatch – Job Recommendation System

> **Find jobs that match your skills, not just your keywords.**

CareerMatch is a web-based **job recommendation system** that helps candidates understand how well their resume matches available job opportunities.

The system reads a candidate's resume, analyzes job descriptions, compares the candidate's skills and background with job requirements, and produces a **matching score with an explanation**.

Instead of simply showing job listings, CareerMatch helps answer:

**"Why is this job suitable for me?"**

and

**"What skills am I missing?"**

---

## ✨ What CareerMatch Does

CareerMatch connects **candidates, resumes, jobs, and matching algorithms** in one system.

### 👩‍💻 For Candidates

A candidate can:

- Create an account
- Upload a resume in PDF/DOCX format
- Extract information from the resume
- View available job opportunities
- Generate job matches
- See a compatibility score
- View matched skills
- Identify missing skills
- Understand why a job matches their profile
- Get suggestions for improving their profile

### 🏢 For Recruiters

Recruiters can:

- Create a recruiter account
- Post job opportunities
- Add job requirements
- View their posted jobs
- Find candidates based on matching scores
- Review candidate-job compatibility

---

## 🧠 How CareerMatch Works

The system follows a simple pipeline:

```text
              Candidate
                  │
                  ▼
            Upload Resume
                  │
                  ▼
          Resume Processing
                  │
                  ▼
          Skill Extraction
                  │
                  ▼
        ┌──────────────────┐
        │ Matching Engine  │
        └──────────────────┘
                  ▲
                  │
                  │
           Job Description
                  │
                  ▼
          Job Processing
                  │
                  ▼
          Required Skills
                  │
                  ▼
          Match Calculation
                  │
                  ▼
       Compatibility Score
                  │
                  ▼
      Matched / Missing Skills
```

### In simple terms

**1. Resume → Information**

The uploaded resume is processed to extract useful information such as skills, education, experience, projects and certifications.

**2. Job Description → Requirements**

The job description is analyzed to identify the skills and requirements expected for the position.

**3. Resume + Job → Comparison**

The candidate profile and job requirements are compared using machine-learning and NLP techniques.

**4. Comparison → Score**

CareerMatch calculates a compatibility score.

**5. Score → Explanation**

Instead of giving only a percentage, the system shows the candidate what matches and what is missing.

---

## 🤖 Machine Learning Used

CareerMatch uses **classical Machine Learning and NLP techniques** rather than relying on an external LLM or AI API.

### TF-IDF

TF-IDF is used to represent important words and terms from resumes and job descriptions.

### Cosine Similarity

Cosine similarity is used to compare the similarity between resume and job-description information.

### Skill Matching

The system identifies relevant skills from resumes and job descriptions using techniques such as:

- Exact matching
- Fuzzy matching
- N-gram detection

### Multi-Factor Matching

The matching process considers multiple factors rather than relying only on text similarity.

The current matching model includes:

| Factor           | Weight |
| ---------------- | -----: |
| Skill similarity |    50% |
| Experience       |    20% |
| Education        |    15% |
| Certifications   |    15% |

The final result is represented as a score between **0 and 100%**.

---

## 💡 Explainable Matching

One of the main ideas behind CareerMatch is that a recommendation should be understandable.

For every match, the system can provide information such as:

- ✅ Skills that match
- ❌ Skills that are missing
- 📊 Skill overlap
- 🎓 Education compatibility
- 💼 Experience compatibility

This makes the recommendation more useful than simply saying:

> "You are a 78% match."

The candidate can understand **why** the score was generated.

---

## 🛠️ Technology Stack

### Backend

- Python
- FastAPI
- SQLAlchemy
- Pydantic

### Machine Learning / NLP

- Scikit-learn
- NLTK
- TF-IDF
- Cosine Similarity
- Fuzzy Matching
- NumPy

### Database

- SQLite
- SQLAlchemy ORM

### Authentication

- JWT Authentication
- Password Hashing

### Frontend

- HTML
- CSS
- JavaScript

### Document Processing

- PDF/DOCX text extraction

---

## 📁 Project Structure

```text
CareerMatch/
│
├── app/
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── database.py
│   ├── auth.py
│   ├── resume_parser.py
│   ├── jd_parser.py
│   ├── matching_engine.py
│   └── ...
│
├── static/
│   ├── css/
│   └── js/
│
├── templates/
│   └── index.html
│
├── sample_data/
│
├── uploads/              # Local user uploads - not committed
├── careermatch.db       # Local database - not committed
│
├── .env                 # Local secrets - not committed
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

# 🚀 Getting Started

## 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/CareerMatch.git
cd CareerMatch
```

## 2. Create a virtual environment

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

## 3. Install dependencies

```bash
pip install -r requirements.txt
```

## 4. Configure environment variables

Create a `.env` file based on `.env.example`.

```bash
copy .env.example .env
```

Then add your own local configuration.

**Never commit `.env` to GitHub.**

## 5. Run the application

```bash
python -m uvicorn app.main:app --reload
```

The application will be available at:

```text
http://localhost:8000
```

FastAPI documentation:

```text
http://localhost:8000/docs
```

---

# 🔐 Security

CareerMatch uses several security mechanisms, including:

- JWT-based authentication
- Password hashing
- SQLAlchemy ORM
- Environment variables for sensitive configuration
- File upload validation
- `.gitignore` protection for local secrets and user files

Sensitive files such as `.env`, local databases, uploaded resumes and credential files should never be committed to the repository.

---

# 📊 Example Workflow

### Candidate

```text
Register
   ↓
Upload Resume
   ↓
Resume Processing
   ↓
View Available Jobs
   ↓
Generate Matches
   ↓
See Match Score
   ↓
View Matched & Missing Skills
```

### Recruiter

```text
Register
   ↓
Create Job
   ↓
Add Job Requirements
   ↓
View Candidates
   ↓
Compare Matches
   ↓
Shortlist Suitable Candidates
```

---

# 🎯 Why I Built CareerMatch

Finding a job is not only about searching for job titles.

A candidate may have the right educational background but lack a few required skills. Another candidate may have the skills but not understand why they are receiving low match results.

CareerMatch was created to make this process more transparent by connecting:

**Resume → Skills → Job Requirements → Matching → Explanation**

The goal is to help candidates understand their current fit and identify areas where they can improve.

---

# 🔬 Project Highlights

- Resume parsing
- Job description analysis
- Skill extraction
- TF-IDF-based text representation
- Cosine similarity
- Multi-factor matching
- Compatibility scoring
- Explainable recommendations
- Candidate and recruiter workflows
- JWT authentication
- REST API using FastAPI

---

# 📚 Academic Project

CareerMatch was developed as a project exploring the application of:

- Natural Language Processing
- Machine Learning
- Recommendation Systems
- Information Extraction
- Full-Stack Web Development

The project focuses on implementing the recommendation logic using traditional ML/NLP techniques rather than depending on external LLM services.

---

# 🚧 Future Improvements

Possible future improvements include:

- Better semantic understanding of resumes
- More advanced skill normalization
- Personalized job recommendations
- Email notifications
- Improved recruiter analytics
- Resume improvement recommendations
- PostgreSQL for production deployment
- Cloud deployment
- Better candidate ranking
- Improved UI/UX

---

# 👩‍💻 Author

Madheswari S
Manimegalai K
Muthupriya S

B.Tech – Computer Science and Business Systems (CSBS)
Kalaignarkarunanidhi Institute of Technology (KIT), Coimbatore, Tamil Nadu

---

## ⭐ If you find this project interesting

Feel free to explore the repository, try the application, and share your feedback.

**CareerMatch — Turning resumes into meaningful job matches.**
## 🎥 CareerMatch Project Demonstration

Watch the complete project demonstration:

[▶️ Watch CareerMatch Demo] 
https://github.com/Madheswari1512/Careermatch/releases/tag/v1.0.0
