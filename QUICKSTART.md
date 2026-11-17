# CareerMatch - Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Windows Users

1. **Run Setup** (First time only)
   ```cmd
   setup.bat
   ```
   This will:
   - Create virtual environment
   - Install all dependencies
   - Download NLTK data
   - Create necessary directories

2. **Start Application**
   ```cmd
   run.bat
   ```

3. **Open Browser**
   - Frontend: `http://localhost:3000/templates/index.html`
   - API: `http://localhost:8000`
   - API Docs: `http://localhost:8000/docs`

### Manual Setup (All Platforms)

```bash
# 1. Create virtual environment
python -m venv venv

# 2. Activate it
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Download NLTK data
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('wordnet')"

# 5. Run the application
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 📝 First Steps

### 1. Register Users

**Candidate Account:**
- Go to Register page
- Name: John Doe
- Email: candidate@test.com
- Password: test123
- Type: Candidate

**Recruiter Account:**
- Go to Register page
- Name: Jane Smith
- Email: recruiter@test.com
- Password: test123
- Type: Recruiter

### 2. As a Candidate

1. **Upload Resume**
   - Click "Upload Resume"
   - Select PDF or DOCX file
   - System will automatically parse it

2. **Find Jobs**
   - Click "Find Job Matches"
   - Wait for matching to complete
   - View your matches sorted by score

3. **View Details**
   - See matched skills
   - See missing skills
   - Check score breakdown

4. **Get Improvements**
   - Click "Get Improvement Tips"
   - See which skills to add
   - See projected score lift

5. **Download Report**
   - Click "Download Report" on any match
   - Get detailed PDF analysis

### 3. As a Recruiter

1. **Post a Job**
   - Fill in job title
   - Add detailed job description
   - Include required skills, experience, education
   - Submit

2. **Find Candidates**
   - Click "Find Candidates"
   - System matches all resumes to your jobs
   - View top candidates

3. **Review Candidates**
   - See match scores
   - Check skill overlap
   - Shortlist or reject candidates

4. **Download Reports**
   - Get detailed candidate analysis
   - Share with team

### 4. Use the Chatbot

Ask questions like:
- "Show my matches"
- "How can I improve my resume?"
- "Explain my match score"
- "What skills should I add?"

## 🧪 Test with Sample Data

### Sample Resume
Located at: `sample_data/sample_resume.txt`

Convert to PDF or use as reference for creating test resumes.

### Sample Job Description
Located at: `sample_data/sample_job.txt`

Use this when posting test jobs.

## 📊 Understanding Scores

### Match Score Breakdown

- **75-100%**: Excellent match - Highly qualified
- **50-74%**: Good match - Qualified with some gaps
- **0-49%**: Fair match - Significant skill gaps

### Score Components

1. **Skills (50%)**: How well skills match
2. **Experience (20%)**: Years of experience match
3. **Education (15%)**: Education level match
4. **Certifications (15%)**: Relevant certifications

## 🔧 Troubleshooting

### Port Already in Use
```bash
# Use different port
python -m uvicorn app.main:app --port 8001
```

### NLTK Data Missing
```bash
python -c "import nltk; nltk.download('all')"
```

### Database Issues
```bash
# Delete database and restart
del careermatch.db  # Windows
rm careermatch.db   # macOS/Linux
```

### Import Errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

## 📖 API Testing

### Using Swagger UI
1. Go to `http://localhost:8000/docs`
2. Click "Authorize"
3. Login to get token
4. Test all endpoints interactively

### Using cURL

**Register:**
```bash
curl -X POST http://localhost:8000/register \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"test@test.com\",\"password\":\"test123\",\"full_name\":\"Test User\",\"user_type\":\"candidate\"}"
```

**Login:**
```bash
curl -X POST http://localhost:8000/token \
  -d "username=test@test.com&password=test123"
```

**Get Matches:**
```bash
curl -X GET http://localhost:8000/matches \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## 🎯 Key Features to Test

1. ✅ Resume parsing with skill extraction
2. ✅ Job description analysis
3. ✅ Automatic matching algorithm
4. ✅ Score calculation and ranking
5. ✅ Feedback system (shortlist/reject/apply)
6. ✅ Adaptive score adjustment
7. ✅ Improvement suggestions
8. ✅ PDF report generation
9. ✅ Chatbot interactions
10. ✅ Analytics and insights

## 📈 Next Steps

1. Upload multiple resumes
2. Create multiple jobs
3. Generate matches
4. Provide feedback
5. See how scores adapt
6. Download reports
7. Get improvement suggestions
8. Chat with assistant

## 💡 Tips

- Use realistic resume data for better results
- Include specific skills in job descriptions
- Provide feedback to see adaptive learning
- Check the explanation for each match
- Use the chatbot for quick insights

## 🆘 Need Help?

- Check API docs: `http://localhost:8000/docs`
- Review README.md for detailed info
- Check console logs for errors
- Verify all dependencies are installed

## 🎓 For Academic Submission

This project demonstrates:
- ✅ Full-stack development (FastAPI + HTML/CSS/JS)
- ✅ Classical ML algorithms (TF-IDF, Cosine Similarity, NMF)
- ✅ NLP techniques (Tokenization, Lemmatization, Named Entity Recognition)
- ✅ Database design (SQLAlchemy ORM)
- ✅ Authentication & Security (JWT)
- ✅ API design (RESTful)
- ✅ Algorithm implementation (Matching, Ranking, Feedback)
- ✅ No external AI APIs (all algorithms implemented from scratch)

Perfect for final-year project submission!
