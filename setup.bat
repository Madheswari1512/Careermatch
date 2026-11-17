@echo off
echo CareerMatch Setup Script
echo ========================
echo.

echo Step 1: Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo Error: Failed to create virtual environment
    pause
    exit /b 1
)
echo Virtual environment created successfully!
echo.

echo Step 2: Activating virtual environment...
call venv\Scripts\activate
echo.

echo Step 3: Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo Error: Failed to install dependencies
    pause
    exit /b 1
)
echo Dependencies installed successfully!
echo.

echo Step 4: Downloading NLTK data...
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('wordnet'); nltk.download('averaged_perceptron_tagger')"
echo NLTK data downloaded successfully!
echo.

echo Step 5: Creating necessary directories...
if not exist "uploads" mkdir uploads
if not exist "sample_data" mkdir sample_data
echo Directories created successfully!
echo.

echo ========================
echo Setup completed successfully!
echo ========================
echo.
echo To run the application:
echo 1. Run: run.bat
echo 2. Open browser: http://localhost:8000
echo 3. API docs: http://localhost:8000/docs
echo.
pause
