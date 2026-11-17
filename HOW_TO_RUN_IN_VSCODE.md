# 🚀 How to Run CareerMatch in VS Code

## 📋 Prerequisites

Before starting, make sure you have:
- ✅ Python 3.8 or higher installed
- ✅ VS Code installed
- ✅ Git (optional)

---

## 🎯 Method 1: Quick Start (Recommended)

### Step 1: Open Project in VS Code

1. Open VS Code
2. Click **File** → **Open Folder**
3. Navigate to and select the `careermatch` folder
4. Click **Select Folder**

### Step 2: Open Integrated Terminal

- Press **Ctrl + `** (backtick) or
- Click **Terminal** → **New Terminal** from the menu
- Or press **Ctrl + Shift + `**

### Step 3: Run Setup (First Time Only)

In the terminal, type:

```cmd
setup.bat
```

Press **Enter** and wait 2-3 minutes for installation.

### Step 4: Start the Application

In the terminal, type:

```cmd
start_all.bat
```

This will open TWO terminal windows:
- **Backend Server** (Port 8000)
- **Frontend Server** (Port 3000)

### Step 5: Open in Browser

Open your browser and go to:
```
http://localhost:3000/templates/index.html
```

**That's it! You're running!** 🎉

---

## 🎯 Method 2: Using VS Code Tasks (Advanced)

### Step 1: Create VS Code Tasks

I'll create task configurations for you automatically.

### Step 2: Run Tasks

1. Press **Ctrl + Shift + P**
2. Type "Tasks: Run Task"
3. Select either:
   - **Start Backend Server**
   - **Start Frontend Server**
   - **Start Both Servers**

---

## 🎯 Method 3: Manual Start (Step by Step)

### Terminal 1 - Backend Server

1. Open terminal in VS Code (**Ctrl + `**)
2. Activate virtual environment:
   ```cmd
   venv\Scripts\activate
   ```
3. Start backend:
   ```cmd
   python start_server.py
   ```
4. You should see:
   ```
   INFO: Uvicorn running on http://0.0.0.0:8000
   ```

### Terminal 2 - Frontend Server

1. Open a NEW terminal (**Ctrl + Shift + `**)
2. Activate virtual environment:
   ```cmd
   venv\Scripts\activate
   ```
3. Start frontend:
   ```cmd
   python serve_frontend.py
   ```
4. You should see:
   ```
   Serving at: http://localhost:3000
   ```

### Open Browser

Go to: `http://localhost:3000/templates/index.html`

---

## 🛑 How to Stop the Servers

### If using start_all.bat:
- Close both terminal windows that opened
- Or press **Ctrl + C** in each terminal

### If using VS Code terminal:
- Press **Ctrl + C** in each terminal
- Or click the trash icon to kill the terminal

---

## 🔧 Troubleshooting in VS Code

### Issue 1: "Python not found"

**Solution:**
1. Press **Ctrl + Shift + P**
2. Type "Python: Select Interpreter"
3. Choose the Python version (3.8+)
4. Try again

### Issue 2: "venv\Scripts\activate not recognized"

**Solution:**
Use PowerShell terminal:
1. Click the **+** dropdown in terminal
2. Select **PowerShell**
3. Run:
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

### Issue 3: Port Already in Use

**Solution:**
1. Open Task Manager (**Ctrl + Shift + Esc**)
2. Find and end Python processes
3. Or change port in `start_server.py`:
   ```python
   port=8001  # Change from 8000
   ```

### Issue 4: Module Not Found

**Solution:**
```cmd
venv\Scripts\activate
pip install -r requirements.txt
```

---

## 📊 VS Code Extensions (Recommended)

Install these for better experience:

1. **Python** (by Microsoft)
   - Syntax highlighting
   - IntelliSense
   - Debugging

2. **Pylance** (by Microsoft)
   - Fast Python language server

3. **REST Client** (by Huachao Mao)
   - Test API endpoints directly in VS Code

4. **SQLite Viewer** (by Florian Klampfer)
   - View the database

---

## 🐛 Debugging in VS Code

### Debug Backend

1. Click **Run and Debug** (Ctrl + Shift + D)
2. Click **create a launch.json file**
3. Select **Python**
4. Add this configuration:

```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Python: FastAPI",
            "type": "python",
            "request": "launch",
            "module": "uvicorn",
            "args": [
                "app.main:app",
                "--reload",
                "--host",
                "0.0.0.0",
                "--port",
                "8000"
            ],
            "jinja": true,
            "justMyCode": true
        }
    ]
}
```

5. Press **F5** to start debugging

### Set Breakpoints

1. Click left of line number to add breakpoint (red dot)
2. Run in debug mode
3. Code will pause at breakpoints

---

## 📁 VS Code Workspace Setup

### Recommended Folder Structure View

```
CAREERMATCH/
├── 📁 app/              (Backend code)
├── 📁 static/           (CSS, JS)
├── 📁 templates/        (HTML)
├── 📁 venv/            (Virtual environment)
├── 📄 start_server.py
├── 📄 serve_frontend.py
└── 📄 requirements.txt
```

### Hide Unnecessary Files

Add to `.vscode/settings.json`:

```json
{
    "files.exclude": {
        "**/__pycache__": true,
        "**/*.pyc": true,
        "venv/": true
    }
}
```

---

## ⚡ Quick Commands Reference

### In VS Code Terminal:

| Command | Description |
|---------|-------------|
| `setup.bat` | First-time setup |
| `start_all.bat` | Start both servers |
| `venv\Scripts\activate` | Activate virtual environment |
| `python start_server.py` | Start backend only |
| `python serve_frontend.py` | Start frontend only |
| `python test_api.py` | Run API tests |
| `pip list` | Show installed packages |

### Keyboard Shortcuts:

| Shortcut | Action |
|----------|--------|
| **Ctrl + `** | Open terminal |
| **Ctrl + Shift + `** | New terminal |
| **Ctrl + C** | Stop server |
| **Ctrl + Shift + P** | Command palette |
| **F5** | Start debugging |
| **Ctrl + Shift + D** | Debug view |

---

## 🎯 Testing in VS Code

### Run API Tests

```cmd
venv\Scripts\activate
python test_api.py
```

### Test Individual Endpoints

1. Install **REST Client** extension
2. Create `test.http` file:

```http
### Test Root
GET http://localhost:8000/

### Register User
POST http://localhost:8000/register
Content-Type: application/json

{
    "email": "test@example.com",
    "password": "test123",
    "full_name": "Test User",
    "user_type": "candidate"
}

### Login
POST http://localhost:8000/token
Content-Type: application/x-www-form-urlencoded

username=test@example.com&password=test123
```

3. Click **Send Request** above each section

---

## 📝 Development Workflow

### Typical Development Session:

1. **Open VS Code** → Open `careermatch` folder
2. **Open Terminal** → Press **Ctrl + `**
3. **Activate venv** → `venv\Scripts\activate`
4. **Start servers** → `start_all.bat`
5. **Open browser** → `http://localhost:3000/templates/index.html`
6. **Make changes** → Edit files in VS Code
7. **Auto-reload** → Backend reloads automatically
8. **Refresh browser** → See frontend changes
9. **Stop servers** → Press **Ctrl + C** in terminals

---

## 🎨 VS Code Tips

### Split Terminal View

1. Click **Split Terminal** icon in terminal
2. Run backend in left, frontend in right
3. See both logs simultaneously

### Multi-Cursor Editing

- **Alt + Click** → Add cursor
- **Ctrl + Alt + ↑/↓** → Add cursor above/below
- **Ctrl + D** → Select next occurrence

### Quick File Navigation

- **Ctrl + P** → Quick open file
- **Ctrl + Shift + F** → Search in all files
- **Ctrl + G** → Go to line

---

## 🔄 Updating the Project

### Pull Latest Changes (if using Git)

```cmd
git pull origin main
venv\Scripts\activate
pip install -r requirements.txt
```

### Reinstall Dependencies

```cmd
venv\Scripts\activate
pip install -r requirements.txt --upgrade
```

---

## 📞 Quick Help

### Check if Everything is Working

1. **Backend**: Open `http://localhost:8000/docs`
   - Should see Swagger API documentation

2. **Frontend**: Open `http://localhost:3000/templates/index.html`
   - Should see CareerMatch landing page

3. **Database**: Check if `careermatch.db` file exists
   - Should be in the root folder

### Common VS Code Issues

**Terminal not opening?**
- Try **Ctrl + Shift + `** instead
- Or use menu: Terminal → New Terminal

**Python not recognized?**
- Install Python from python.org
- Restart VS Code after installation

**Can't activate venv?**
- Make sure you're in the `careermatch` folder
- Check if `venv` folder exists
- Run `setup.bat` if missing

---

## 🎉 You're All Set!

Your CareerMatch application is now running in VS Code!

**Quick Start Command:**
```cmd
start_all.bat
```

**Access Application:**
```
http://localhost:3000/templates/index.html
```

**API Documentation:**
```
http://localhost:8000/docs
```

---

## 📚 Additional Resources

- **README.md** - Main documentation
- **QUICKSTART.md** - 5-minute guide
- **PROJECT_DOCUMENTATION.md** - Technical details
- **INSTALLATION_GUIDE.md** - Detailed setup

**Happy Coding! 🚀**
