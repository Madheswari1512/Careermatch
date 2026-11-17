# 🎯 CareerMatch - Complete Run Instructions

## 📋 Table of Contents
1. [Quick Start](#quick-start)
2. [VS Code Method](#vs-code-method)
3. [Command Line Method](#command-line-method)
4. [Troubleshooting](#troubleshooting)
5. [Testing](#testing)

---

## 🚀 Quick Start

### Absolute Fastest Way (3 Commands)

```cmd
cd careermatch
setup.bat
start_all.bat
```

Then open: **http://localhost:3000/templates/index.html**

---

## 💻 VS Code Method (Recommended)

### Step-by-Step:

1. **Open VS Code**
   - Launch Visual Studio Code

2. **Open Project Folder**
   - File → Open Folder
   - Navigate to `careermatch` folder
   - Click "Select Folder"

3. **Open Terminal**
   - Press `Ctrl + `` (backtick)
   - Or: Terminal → New Terminal

4. **First Time Setup** (Skip if already done)
   ```cmd
   setup.bat
   ```
   Wait 2-3 minutes for installation

5. **Start Application**
   ```cmd
   start_all.bat
   ```
   
   Two windows will open:
   - Backend Server (Port 8000)
   - Frontend Server (Port 3000)

6. **Open Browser**
   ```
   http://localhost:3000/templates/index.html
   ```

### Using VS Code Tasks:

1. Press `Ctrl + Shift + P`
2. Type: "Tasks: Run Task"
3. Select: "Start Both Servers"

### Debug Mode:

1. Press `Ctrl + Shift + D`
2. Select: "Python: FastAPI Backend"
3. Press `F5`

---

## 🖥️ Command Line Method

### Windows Command Prompt:

```cmd
# Navigate to project
cd path\to\careermatch

# First time setup
setup.bat

# Start servers
start_all.bat
```

### Windows PowerShell:

```powershell
# Navigate to project
cd path\to\careermatch

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Start backend (Terminal 1)
python start_server.py

# Start frontend (Terminal 2 - new window)
python serve_frontend.py
```

### Manual Start (Two Terminals):

**Terminal 1 - Backend:**
```cmd
cd careermatch
venv\Scripts\activate
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**
```cmd
cd careermatch
venv\Scripts\activate
python serve_frontend.py
```

---

## 🔧 Troubleshooting

### Issue 1: "Python not found"

**Symptoms:**
```
'python' is not recognized as an internal or external command
```

**Solution:**
1. Install Python from [python.org](https://python.org)
2. During installation, check "Add Python to PATH"
3. Restart terminal/VS Code
4. Try: `python --version`

### Issue 2: "venv not found"

**Symptoms:**
```
The system cannot find the path specified
```

**Solution:**
```cmd
# Run setup first
setup.bat
```

### Issue 3: "Port already in use"

**Symptoms:**
```
ERROR: [Errno 10048] error while attempting to bind on address
```

**Solution:**

**Option A - Kill existing process:**
```cmd
# Find process using port 8000
netstat -ano | findstr :8000

# Kill process (replace PID with actual number)
taskkill /PID <PID> /F
```

**Option B - Change port:**

Edit `start_server.py`:
```python
uvicorn.run(
    "app.main:app",
    host="0.0.0.0",
    port=8001,  # Changed from 8000
    reload=True
)
```

### Issue 4: "Module not found"

**Symptoms:**
```
ModuleNotFoundError: No module named 'fastapi'
```

**Solution:**
```cmd
venv\Scripts\activate
pip install -r requirements.txt
```

### Issue 5: CORS Error in Browser

**Symptoms:**
```
Access to fetch at 'http://localhost:8000' has been blocked by CORS policy
```

**Solution:**
- Backend server not running
- Start backend: `python start_server.py`
- Refresh browser

### Issue 6: Database Error

**Symptoms:**
```
sqlalchemy.exc.OperationalError
```

**Solution:**
```cmd
# Delete database and restart
del careermatch.db
# Restart servers - database will be recreated
```

---

## 🧪 Testing

### Test if Everything Works:

**1. Test Backend:**
```cmd
curl http://localhost:8000/
```

Expected output:
```json
{"message":"CareerMatch API - AI Driven Career & Job Alignment System"}
```

**2. Test API Documentation:**

Open in browser:
```
http://localhost:8000/docs
```

Should see Swagger UI with all endpoints.

**3. Test Frontend:**

Open in browser:
```
http://localhost:3000/templates/index.html
```

Should see CareerMatch landing page.

**4. Run Automated Tests:**
```cmd
venv\Scripts\activate
python test_api.py
```

### Manual Testing Workflow:

1. **Register as Candidate**
   - Email: candidate@test.com
   - Password: test123
   - Type: Candidate

2. **Upload Resume**
   - Use sample file from `sample_data/sample_resume.txt`
   - Or create your own

3. **Register as Recruiter** (new browser tab/incognito)
   - Email: recruiter@test.com
   - Password: test123
   - Type: Recruiter

4. **Post Job**
   - Use job descriptions provided earlier
   - Or create your own

5. **Generate Matches**
   - Click "Find Job Matches" (candidate)
   - Or "Find Candidates" (recruiter)

6. **View Results**
   - Check match scores
   - View top 10 candidates
   - Download reports

---

## 📊 Verification Checklist

Before considering setup complete, verify:

- [ ] Backend server running on port 8000
- [ ] Frontend server running on port 3000
- [ ] Can access http://localhost:8000/docs
- [ ] Can access http://localhost:3000/templates/index.html
- [ ] Can register new user
- [ ] Can login
- [ ] Can upload resume (candidate)
- [ ] Can post job (recruiter)
- [ ] Can generate matches
- [ ] Can view match scores
- [ ] Database file `careermatch.db` exists

---

## 🎯 Different Run Scenarios

### Scenario 1: Development (with auto-reload)

```cmd
# Backend with auto-reload
python start_server.py

# Frontend
python serve_frontend.py
```

Changes to Python files automatically reload backend.

### Scenario 2: Production-like

```cmd
# Backend without reload
venv\Scripts\activate
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

# Frontend
python serve_frontend.py
```

### Scenario 3: Testing Only

```cmd
# Just run tests
venv\Scripts\activate
python test_api.py
```

### Scenario 4: API Only (no frontend)

```cmd
# Just backend
python start_server.py
```

Access API at: http://localhost:8000/docs

---

## 🛑 How to Stop

### Method 1: Using Ctrl+C
- Press `Ctrl + C` in each terminal
- Servers will stop gracefully

### Method 2: Close Windows
- Close terminal windows
- Processes will terminate

### Method 3: Task Manager
1. Open Task Manager (`Ctrl + Shift + Esc`)
2. Find Python processes
3. End tasks

### Method 4: VS Code
- Click trash icon in terminal
- Or close VS Code

---

## 📁 File Structure Reference

```
careermatch/
├── app/                    # Backend application
│   ├── main.py            # FastAPI app
│   ├── models.py          # Database models
│   ├── resume_parser.py   # Resume parsing
│   └── ...
├── static/                # Frontend assets
│   ├── css/
│   └── js/
├── templates/             # HTML files
│   └── index.html
├── venv/                  # Virtual environment
├── start_server.py        # Backend starter
├── serve_frontend.py      # Frontend starter
├── start_all.bat          # Start both
├── setup.bat              # Setup script
└── requirements.txt       # Dependencies
```

---

## 🔗 Important URLs

| Service | URL | Description |
|---------|-----|-------------|
| Frontend | http://localhost:3000/templates/index.html | Main application |
| Backend API | http://localhost:8000 | API root |
| API Docs | http://localhost:8000/docs | Swagger UI |
| API Redoc | http://localhost:8000/redoc | Alternative docs |

---

## 💡 Pro Tips

1. **Keep terminals open** - Don't close them while using the app
2. **Use VS Code tasks** - Easier than manual commands
3. **Check logs** - Terminal shows errors and requests
4. **Use API docs** - Test endpoints at /docs
5. **Save work** - Database persists between runs

---

## 📞 Quick Help

### Can't start servers?
→ Run `setup.bat` first

### Servers running but can't access?
→ Check firewall settings

### Changes not reflecting?
→ Refresh browser (Ctrl + F5)

### Database issues?
→ Delete `careermatch.db` and restart

### Still stuck?
→ Check `INSTALLATION_GUIDE.md` for detailed help

---

## ✅ Success Indicators

You know it's working when you see:

**Backend Terminal:**
```
INFO: Uvicorn running on http://0.0.0.0:8000
INFO: Application startup complete.
```

**Frontend Terminal:**
```
Serving at: http://localhost:3000
```

**Browser:**
- CareerMatch landing page loads
- Can register and login
- Can upload files
- Can see matches

---

## 🎉 You're Ready!

**Quick Start Command:**
```cmd
start_all.bat
```

**Access Application:**
```
http://localhost:3000/templates/index.html
```

**Happy Coding! 🚀**

---

## 📚 Additional Documentation

- **HOW_TO_RUN_IN_VSCODE.md** - Detailed VS Code guide
- **VSCODE_QUICK_START.txt** - Quick reference
- **README.md** - Main documentation
- **QUICKSTART.md** - 5-minute guide
- **INSTALLATION_GUIDE.md** - Detailed setup
- **PROJECT_DOCUMENTATION.md** - Technical details

---

*Last Updated: Project Complete*  
*Version: 1.0.0*  
*Status: Production Ready ✅*
