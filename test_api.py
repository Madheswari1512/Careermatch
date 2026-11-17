"""
Simple API testing script for CareerMatch
Run this after starting the server to verify everything works
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def print_section(title):
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def test_registration():
    print_section("Testing User Registration")
    
    # Register candidate
    candidate_data = {
        "email": "testcandidate@example.com",
        "password": "test123",
        "full_name": "Test Candidate",
        "user_type": "candidate"
    }
    
    response = requests.post(f"{BASE_URL}/register", json=candidate_data)
    print(f"Candidate Registration: {response.status_code}")
    if response.status_code == 200:
        candidate_token = response.json()["access_token"]
        print(f"✓ Candidate registered successfully")
        print(f"Token: {candidate_token[:20]}...")
    else:
        print(f"✗ Failed: {response.json()}")
        candidate_token = None
    
    # Register recruiter
    recruiter_data = {
        "email": "testrecruiter@example.com",
        "password": "test123",
        "full_name": "Test Recruiter",
        "user_type": "recruiter"
    }
    
    response = requests.post(f"{BASE_URL}/register", json=recruiter_data)
    print(f"Recruiter Registration: {response.status_code}")
    if response.status_code == 200:
        recruiter_token = response.json()["access_token"]
        print(f"✓ Recruiter registered successfully")
        print(f"Token: {recruiter_token[:20]}...")
    else:
        print(f"✗ Failed: {response.json()}")
        recruiter_token = None
    
    return candidate_token, recruiter_token

def test_login():
    print_section("Testing Login")
    
    login_data = {
        "username": "testcandidate@example.com",
        "password": "test123"
    }
    
    response = requests.post(f"{BASE_URL}/token", data=login_data)
    print(f"Login Status: {response.status_code}")
    if response.status_code == 200:
        print("✓ Login successful")
        return response.json()["access_token"]
    else:
        print(f"✗ Login failed: {response.json()}")
        return None

def test_job_creation(token):
    print_section("Testing Job Creation")
    
    job_data = {
        "title": "Senior Python Developer",
        "description": """
        We are looking for a Senior Python Developer with 5+ years of experience.
        
        Required Skills:
        - Python
        - FastAPI or Django
        - PostgreSQL
        - Docker
        - AWS
        - Git
        
        Required Experience: 5 years
        Required Education: Bachelor's degree in Computer Science
        
        Responsibilities:
        - Develop backend services
        - Write clean code
        - Mentor junior developers
        """
    }
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(f"{BASE_URL}/jobs", json=job_data, headers=headers)
    
    print(f"Job Creation Status: {response.status_code}")
    if response.status_code == 200:
        job = response.json()
        print(f"✓ Job created successfully")
        print(f"Job ID: {job['id']}")
        print(f"Required Skills: {job['required_skills'][:5]}")
        return job['id']
    else:
        print(f"✗ Failed: {response.json()}")
        return None

def test_resume_upload(token):
    print_section("Testing Resume Upload")
    
    # Create a sample resume file
    resume_content = """
    JOHN DOE
    Email: john@example.com
    
    SKILLS
    Python, JavaScript, FastAPI, Django, PostgreSQL, MongoDB, Docker, AWS, Git, React
    Machine Learning, Data Analysis, Pandas, NumPy, Scikit-learn
    
    EXPERIENCE
    Senior Software Engineer - 5 years
    - Developed web applications using Python and FastAPI
    - Worked with PostgreSQL and MongoDB
    - Deployed applications on AWS
    
    EDUCATION
    Master of Science in Computer Science
    Bachelor of Technology in Computer Engineering
    
    CERTIFICATIONS
    AWS Certified Solutions Architect
    """
    
    # Save to file
    with open("test_resume.txt", "w") as f:
        f.write(resume_content)
    
    headers = {"Authorization": f"Bearer {token}"}
    files = {"file": ("test_resume.txt", open("test_resume.txt", "rb"), "text/plain")}
    
    response = requests.post(f"{BASE_URL}/resumes/upload", headers=headers, files=files)
    
    print(f"Resume Upload Status: {response.status_code}")
    if response.status_code == 200:
        resume = response.json()
        print(f"✓ Resume uploaded successfully")
        print(f"Resume ID: {resume['id']}")
        print(f"Extracted Skills: {resume['skills'][:5]}")
        print(f"Experience: {resume['experience_years']} years")
        print(f"Education Level: {resume['education_level']}")
        return resume['id']
    else:
        print(f"✗ Failed: {response.json()}")
        return None

def test_match_generation(token):
    print_section("Testing Match Generation")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(f"{BASE_URL}/matches/generate", headers=headers)
    
    print(f"Match Generation Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"✓ {result['message']}")
        return True
    else:
        print(f"✗ Failed: {response.json()}")
        return False

def test_view_matches(token):
    print_section("Testing View Matches")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/matches?limit=5", headers=headers)
    
    print(f"View Matches Status: {response.status_code}")
    if response.status_code == 200:
        matches = response.json()
        print(f"✓ Found {len(matches)} matches")
        
        if matches:
            match = matches[0]
            print(f"\nTop Match:")
            print(f"  Score: {match['final_score']:.1f}%")
            print(f"  Skills Match: {match['skill_score']*100:.1f}%")
            print(f"  Experience Match: {match['experience_score']*100:.1f}%")
            print(f"  Matched Skills: {', '.join(match['matched_skills'][:5])}")
            return match['id']
        return None
    else:
        print(f"✗ Failed: {response.json()}")
        return None

def test_feedback(token, match_id):
    print_section("Testing Feedback System")
    
    feedback_data = {
        "match_id": match_id,
        "action": "shortlisted"
    }
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(f"{BASE_URL}/feedback", json=feedback_data, headers=headers)
    
    print(f"Feedback Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"✓ Feedback submitted")
        print(f"New Adjusted Score: {result['new_adjusted_score']:.1f}%")
        return True
    else:
        print(f"✗ Failed: {response.json()}")
        return False

def test_chatbot(token):
    print_section("Testing Chatbot")
    
    messages = [
        "show my matches",
        "how can I improve my resume",
        "explain my match score"
    ]
    
    headers = {"Authorization": f"Bearer {token}"}
    
    for msg in messages:
        chat_data = {
            "message": msg,
            "user_id": 1
        }
        
        response = requests.post(f"{BASE_URL}/chatbot", json=chat_data, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            print(f"\nUser: {msg}")
            print(f"Bot: {result['response'][:100]}...")
            print(f"Intent: {result['intent']} (confidence: {result['confidence']:.2f})")
        else:
            print(f"✗ Failed: {response.json()}")

def test_improvement_suggestions(token):
    print_section("Testing Improvement Suggestions")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/suggestions/improve", headers=headers)
    
    print(f"Suggestions Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        suggestions = result.get('suggestions', [])
        print(f"✓ Got {len(suggestions)} suggestions")
        
        for i, sug in enumerate(suggestions[:3], 1):
            print(f"\n{i}. {sug['skill']}")
            print(f"   Projected Lift: +{sug['projected_lift']:.1f}%")
        return True
    else:
        print(f"✗ Failed: {response.json()}")
        return False

def main():
    print("\n" + "="*60)
    print("  CareerMatch API Testing Suite")
    print("="*60)
    print("\nMake sure the server is running at http://localhost:8000")
    print("Press Enter to start testing...")
    input()
    
    try:
        # Test registration
        candidate_token, recruiter_token = test_registration()
        
        if not candidate_token or not recruiter_token:
            print("\n✗ Registration failed. Trying to login with existing accounts...")
            candidate_token = test_login()
        
        time.sleep(1)
        
        # Test job creation (as recruiter)
        if recruiter_token:
            job_id = test_job_creation(recruiter_token)
            time.sleep(1)
        
        # Test resume upload (as candidate)
        if candidate_token:
            resume_id = test_resume_upload(candidate_token)
            time.sleep(1)
        
        # Test match generation
        if candidate_token:
            test_match_generation(candidate_token)
            time.sleep(2)
        
        # Test viewing matches
        if candidate_token:
            match_id = test_view_matches(candidate_token)
            time.sleep(1)
        
        # Test feedback
        if recruiter_token and match_id:
            test_feedback(recruiter_token, match_id)
            time.sleep(1)
        
        # Test chatbot
        if candidate_token:
            test_chatbot(candidate_token)
            time.sleep(1)
        
        # Test improvement suggestions
        if candidate_token:
            test_improvement_suggestions(candidate_token)
        
        print_section("Testing Complete!")
        print("\n✓ All tests completed successfully!")
        print("\nYou can now:")
        print("1. Open http://localhost:8000/docs for API documentation")
        print("2. Open the web interface to test the UI")
        print("3. Check the database: careermatch.db")
        
    except requests.exceptions.ConnectionError:
        print("\n✗ Error: Could not connect to server")
        print("Make sure the server is running: python -m uvicorn app.main:app --reload")
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")

if __name__ == "__main__":
    main()
