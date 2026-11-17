# CareerMatch - Complete Installation Guide

## 📋 Prerequisites

### Required Software
- **Python 3.8 or higher** - [Download](https://www.python.org/downloads/)
- **pip** (comes with Python)
- **Git** (optional) - [Download](https://git-scm.com/downloads)

### System Requirements
- **OS**: Windows 10/11, macOS 10.14+, or Linux
- **RAM**: 4GB minimum, 8GB recommended
- **Disk Space**: 500MB for project + dependencies
- **Internet**: Required for initial setup

---

## 🚀 Installation Methods

### Method 1: Automated Setup (Windows - RECOMMENDED)

1. **Download the project**
   ```cmd
   cd path\to\careermatch
   ```

2. **Run setup script**
   ```cmd
   setup.bat
   ```
   
   This will automatically:
   - Create virtual environment
   - Install all dependencies
   - Download NLTK data
   - Create necessary directories

3. **Start the application**
   ```cmd
   start_all.bat
   ```

4. **Access the application**
   - Frontend: http://localhost:3000/templates/index.html
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Method 2: Manual Setup (All Platforms)

#### Step 1: Navigate to Project Directory
```bash
cd path/to/careermatch
```

#### Step 2: Create Virtual Environment
```bash
# Windows
python -m venv venv

# macOS/Linux
python3 -m venv venv
```

#### Step 3: Activate Virtual Environment
```bash
# Windows (Command Prompt)
venv\Scripts\activate

# Windows (PowerShell)
venv\Scripts\Activate.ps1

# macOS/Linux
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

#### Step 4: Install Dependencies
```bash
pip install -r requirements.txt
```

This will install:
- FastAPI & Uvicorn
- SQLAlchemy
- NLTK & spaCy
- Scikit-learn
- Pandas & NumPy
- ReportLab
- And all other dependencies

#### Step 5: Download NLTK Data
```bash
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('wordnet'); nltk.download('averaged_perceptron_tagger')"
```

#### Step 6: Create Necessary Directories
```bash
# Windows
mkdir uploads
mkdir sample_data

# macOS/Linux
mkdir -p uploads sample_data
```

#### Step 7: Configure Environment
```bash
# Copy example env file
# Windows
copy .env.example .env

# macOS/Linux
cp .env.example .env
```

Edit `.env` if needed (defaults work for development).

#### Step 8: Start Backend Server
```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Step 9: Start Frontend Server (New Terminal)
```bash
# Activate venv first
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

# Start frontend server
python serve_frontend.py
```

#### Step 10: Access Application
- Frontend: http://localhost:3000/templates/index.html
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs

---

## 🔧 Configuration

### Database Configuration

**SQLite (Default - Development):**
```env
DATABASE_URL=sqlite:///./careermatch.db
```

**PostgreSQL (Production):**
```env
DATABASE_URL=postgresql://username:password@localhost:5432/careermatch
```

### Security Configuration

**Generate Secret Key:**
```python
import secrets
print(secrets.token_urlsafe(32))
```

Update `.env`:
```env
SECRET_KEY=your-generated-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

---

## ✅ Verification

### Test Installation

Run the test script:
```bash
python test_api.py
```

This will test:
- User registration
- Login
- Resume upload
- Job creation
- Match generation
- Feedback system
- Chatbot
- Suggestions

### Manual Verification

1. **Check Backend**
   - Open: http://localhost:8000
   - Should see: `{"message": "CareerMatch API..."}`

2. **Check API Docs**
   - Open: http://localhost:8000/docs
   - Should see: Interactive Swagger UI

3. **Check Frontend**
   - Open: http://localhost:3000/templates/index.html
   - Should see: Landing page with Login/Register

4. **Check Database**
   - File `careermatch.db` should exist
   - Size should be > 0 bytes

---

## 🐛 Troubleshooting

### Common Issues

#### 1. Python Not Found
**Error:** `'python' is not recognized as an internal or external command`

**Solution:**
- Install Python from python.org
- During installation, check "Add Python to PATH"
- Restart terminal after installation
- Try `python3` instead of `python`

#### 2. pip Not Found
**Error:** `'pip' is not recognized`

**Solution:**
```bash
python -m ensurepip --upgrade
```

#### 3. Virtual Environment Activation Failed (Windows PowerShell)
**Error:** `cannot be loaded because running scripts is disabled`

**Solution:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

#### 4. Port Already in Use
**Error:** `Address already in use`

**Solution:**
```bash
# Use different port
python -m uvicorn app.main:app --port 8001

# Or kill process using port
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux
lsof -ti:8000 | xargs kill -9
```

#### 5. NLTK Data Not Found
**Error:** `Resource punkt not found`

**Solution:**
```python
import nltk
nltk.download('all')
```

#### 6. Module Not Found
**Error:** `ModuleNotFoundError: No module named 'fastapi'`

**Solution:**
```bash
# Make sure venv is activated
pip install -r requirements.txt --force-reinstall
```

#### 7. Database Locked
**Error:** `database is locked`

**Solution:**
```bash
# Close all connections and restart
# Or delete and recreate database
rm careermatch.db  # macOS/Linux
del careermatch.db  # Windows
```

#### 8. Permission Denied (uploads directory)
**Error:** `Permission denied: 'uploads'`

**Solution:**
```bash
# Windows
icacls uploads /grant Everyone:F

# macOS/Linux
chmod 777 uploads
```

#### 9. SSL Certificate Error
**Error:** `SSL: CERTIFICATE_VERIFY_FAILED`

**Solution:**
```bash
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
```

#### 10. Frontend Not Loading
**Error:** Blank page or 404

**Solution:**
- Check if frontend server is running
- Verify URL: http://localhost:3000/templates/index.html
- Check browser console for errors
- Try different browser
- Clear browser cache

---

## 🔄 Updating

### Update Dependencies
```bash
pip install -r requirements.txt --upgrade
```

### Update NLTK Data
```bash
python -c "import nltk; nltk.download('all')"
```

### Reset Database
```bash
# Backup first (optional)
copy careermatch.db careermatch.db.backup  # Windows
cp careermatch.db careermatch.db.backup    # macOS/Linux

# Delete database
del careermatch.db   # Windows
rm careermatch.db    # macOS/Linux

# Restart application (database will be recreated)
```

---

## 🐳 Docker Installation (Alternative)

### Create Dockerfile
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('wordnet')"

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Build and Run
```bash
# Build image
docker build -t careermatch .

# Run container
docker run -p 8000:8000 -v $(pwd)/uploads:/app/uploads careermatch
```

---

## 📦 Production Deployment

### Using Gunicorn
```bash
pip install gunicorn

gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Using Nginx (Reverse Proxy)
```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /static {
        alias /path/to/careermatch/static;
    }
}
```

### Environment Variables (Production)
```env
DATABASE_URL=postgresql://user:pass@host:5432/careermatch
SECRET_KEY=<strong-random-key>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

---

## 🧪 Development Setup

### Install Development Dependencies
```bash
pip install pytest pytest-cov black flake8 mypy
```

### Run Tests
```bash
pytest
```

### Code Formatting
```bash
black app/
```

### Linting
```bash
flake8 app/
```

---

## 📱 Platform-Specific Notes

### Windows
- Use Command Prompt or PowerShell
- Paths use backslashes `\`
- Use `venv\Scripts\activate`
- Use `.bat` scripts for automation

### macOS
- Use Terminal
- Paths use forward slashes `/`
- Use `source venv/bin/activate`
- May need to use `python3` and `pip3`

### Linux
- Use Terminal
- Paths use forward slashes `/`
- Use `source venv/bin/activate`
- May need sudo for system-wide packages

---

## 🆘 Getting Help

### Check Logs
```bash
# Backend logs
# Check terminal where uvicorn is running

# Frontend logs
# Check browser console (F12)
```

### Enable Debug Mode
In `app/main.py`:
```python
app = FastAPI(debug=True)
```

### Verbose Logging
```bash
python -m uvicorn app.main:app --log-level debug
```

### Community Support
- Check README.md
- Review PROJECT_DOCUMENTATION.md
- Check API docs at /docs
- Review error messages carefully

---

## ✨ Post-Installation

### First Steps
1. Register a candidate account
2. Register a recruiter account
3. Upload a sample resume
4. Post a sample job
5. Generate matches
6. Explore features

### Sample Data
Use files in `sample_data/` directory:
- `sample_resume.txt` - Example resume
- `sample_job.txt` - Example job description

### Testing
Run comprehensive tests:
```bash
python test_api.py
```

---

## 🎓 For Academic Use

### Submission Checklist
- ✅ All dependencies installed
- ✅ Application runs without errors
- ✅ Database created and populated
- ✅ All features working
- ✅ Documentation complete
- ✅ Code commented
- ✅ Tests passing

### Demo Preparation
1. Clean database
2. Prepare sample data
3. Test all features
4. Prepare presentation
5. Document any issues

---

## 📞 Support

If you encounter issues not covered here:
1. Check error messages carefully
2. Review documentation
3. Check API docs at /docs
4. Verify all dependencies installed
5. Try fresh installation

---

**Installation complete! You're ready to use CareerMatch.**

For usage instructions, see QUICKSTART.md
For technical details, see PROJECT_DOCUMENTATION.md
