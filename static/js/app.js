const API_URL = 'http://localhost:8000';
let token = localStorage.getItem('token');
let currentUser = null;

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    if (token) {
        loadUser();
    }
    
    // Event listeners
    document.getElementById('loginFormElement').addEventListener('submit', handleLogin);
    document.getElementById('registerFormElement').addEventListener('submit', handleRegister);
    document.getElementById('logoutLink').addEventListener('click', handleLogout);
    
    if (document.getElementById('resumeUploadForm')) {
        document.getElementById('resumeUploadForm').addEventListener('submit', handleResumeUpload);
    }
    
    if (document.getElementById('jobPostForm')) {
        document.getElementById('jobPostForm').addEventListener('submit', handleJobPost);
    }
    
    if (document.getElementById('chatForm')) {
        document.getElementById('chatForm').addEventListener('submit', handleChat);
    }
});

// Navigation functions
function showLogin() {
    document.getElementById('landingPage').classList.add('d-none');
    document.getElementById('registerForm').classList.add('d-none');
    document.getElementById('loginForm').classList.remove('d-none');
}

function showRegister() {
    document.getElementById('landingPage').classList.add('d-none');
    document.getElementById('loginForm').classList.add('d-none');
    document.getElementById('registerForm').classList.remove('d-none');
}

function showDashboard() {
    document.getElementById('landingPage').classList.add('d-none');
    document.getElementById('loginForm').classList.add('d-none');
    document.getElementById('registerForm').classList.add('d-none');
    document.getElementById('dashboard').classList.remove('d-none');
    
    document.getElementById('loginLink').classList.add('d-none');
    document.getElementById('registerLink').classList.add('d-none');
    document.getElementById('logoutItem').classList.remove('d-none');
}

// Auth functions
async function handleLogin(e) {
    e.preventDefault();
    
    const email = document.getElementById('loginEmail').value;
    const password = document.getElementById('loginPassword').value;
    
    const formData = new FormData();
    formData.append('username', email);
    formData.append('password', password);
    
    try {
        const response = await fetch(`${API_URL}/token`, {
            method: 'POST',
            body: formData
        });
        
        if (response.ok) {
            const data = await response.json();
            token = data.access_token;
            localStorage.setItem('token', token);
            await loadUser();
            showDashboard();
        } else {
            alert('Login failed. Please check your credentials.');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('An error occurred during login.');
    }
}

async function handleRegister(e) {
    e.preventDefault();
    
    const userData = {
        full_name: document.getElementById('registerName').value,
        email: document.getElementById('registerEmail').value,
        password: document.getElementById('registerPassword').value,
        user_type: document.getElementById('registerUserType').value
    };
    
    try {
        const response = await fetch(`${API_URL}/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(userData)
        });
        
        if (response.ok) {
            const data = await response.json();
            token = data.access_token;
            localStorage.setItem('token', token);
            await loadUser();
            showDashboard();
        } else {
            const error = await response.json();
            alert(error.detail || 'Registration failed.');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('An error occurred during registration.');
    }
}

function handleLogout() {
    token = null;
    currentUser = null;
    localStorage.removeItem('token');
    location.reload();
}

async function loadUser() {
    try {
        const response = await fetch(`${API_URL}/users/me`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            currentUser = await response.json();
            document.getElementById('dashboardTitle').textContent = `Welcome, ${currentUser.full_name}!`;
            
            if (currentUser.user_type === 'candidate') {
                document.getElementById('candidateDashboard').classList.remove('d-none');
                document.getElementById('recruiterDashboard').classList.add('d-none');
                
                // Load applied jobs for candidate
                setTimeout(() => loadAppliedJobs(), 500);
            } else {
                document.getElementById('candidateDashboard').classList.add('d-none');
                document.getElementById('recruiterDashboard').classList.remove('d-none');
                
                // Load posted jobs for recruiter
                setTimeout(() => loadMyJobs(), 500);
            }
        }
    } catch (error) {
        console.error('Error loading user:', error);
    }
}

// Resume upload
async function handleResumeUpload(e) {
    e.preventDefault();
    
    const fileInput = document.getElementById('resumeFile');
    const file = fileInput.files[0];
    
    if (!file) {
        alert('Please select a file');
        return;
    }
    
    const formData = new FormData();
    formData.append('file', file);
    
    try {
        const response = await fetch(`${API_URL}/resumes/upload`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`
            },
            body: formData
        });
        
        if (response.ok) {
            const data = await response.json();
            alert('Resume uploaded and parsed successfully!');
            console.log('Parsed data:', data);
            fileInput.value = '';
        } else {
            const error = await response.json();
            alert(error.detail || 'Upload failed.');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('An error occurred during upload.');
    }
}

// Job posting
async function handleJobPost(e) {
    e.preventDefault();
    
    const jobData = {
        title: document.getElementById('jobTitle').value,
        description: document.getElementById('jobDescription').value
    };
    
    try {
        const response = await fetch(`${API_URL}/jobs`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify(jobData)
        });
        
        if (response.ok) {
            alert('Job posted successfully!');
            document.getElementById('jobPostForm').reset();
            
            // Reload jobs list
            loadMyJobs();
        } else {
            const error = await response.json();
            alert(error.detail || 'Job posting failed.');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('An error occurred while posting job.');
    }
}

// Generate matches
async function generateMatches() {
    try {
        const response = await fetch(`${API_URL}/matches/generate`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            alert(data.message);
            viewMatches();
        } else {
            const error = await response.json();
            alert(error.detail || 'Failed to generate matches.');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('An error occurred while generating matches.');
    }
}

// View matches
async function viewMatches() {
    try {
        const response = await fetch(`${API_URL}/matches?limit=50`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            const matches = await response.json();
            displayMatches(matches);
            
            // Scroll to matches section
            document.getElementById('matchesList').scrollIntoView({ behavior: 'smooth' });
        } else {
            const error = await response.json();
            alert(error.detail || 'Failed to load matches.');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('An error occurred while loading matches.');
    }
}

// Load my jobs (for recruiters)
async function loadMyJobs() {
    try {
        const response = await fetch(`${API_URL}/jobs/me`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            const jobs = await response.json();
            displayMyJobs(jobs);
        }
    } catch (error) {
        console.error('Error loading jobs:', error);
    }
}

// Display my jobs with top candidates
function displayMyJobs(jobs) {
    const jobsList = document.getElementById('myJobsList');
    
    if (!jobs || jobs.length === 0) {
        jobsList.innerHTML = '<p class="text-muted">No jobs posted yet. Post your first job above!</p>';
        return;
    }
    
    let html = '<div class="accordion" id="jobsAccordion">';
    
    jobs.forEach((job, index) => {
        html += `
            <div class="accordion-item mb-3">
                <h2 class="accordion-header" id="heading${job.id}">
                    <button class="accordion-button ${index !== 0 ? 'collapsed' : ''}" type="button" 
                            data-bs-toggle="collapse" data-bs-target="#collapse${job.id}">
                        <div class="w-100">
                            <strong>${job.title}</strong>
                            <span class="badge bg-primary ms-2">${job.required_skills.length} skills</span>
                            <span class="badge bg-info ms-1">${job.required_experience} yrs exp</span>
                        </div>
                    </button>
                </h2>
                <div id="collapse${job.id}" class="accordion-collapse collapse ${index === 0 ? 'show' : ''}" 
                     data-bs-parent="#jobsAccordion">
                    <div class="accordion-body">
                        <p><strong>Required Skills:</strong> ${job.required_skills.join(', ')}</p>
                        <p><strong>Experience:</strong> ${job.required_experience} years</p>
                        <p><strong>Education:</strong> Level ${job.required_education}</p>
                        <button class="btn btn-sm btn-success" onclick="loadTopCandidates(${job.id})">
                            View Top 10 Candidates
                        </button>
                        <button class="btn btn-sm btn-primary" onclick="viewJobMatches(${job.id})">
                            View All Matches
                        </button>
                        <div id="topCandidates${job.id}" class="mt-3"></div>
                    </div>
                </div>
            </div>
        `;
    });
    
    html += '</div>';
    jobsList.innerHTML = html;
}

// Load top candidates for a job
async function loadTopCandidates(jobId) {
    try {
        const response = await fetch(`${API_URL}/matches?limit=100`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            const allMatches = await response.json();
            // Filter matches for this job and get top 10
            const jobMatches = allMatches
                .filter(m => m.job_id === jobId)
                .sort((a, b) => b.adjusted_score - a.adjusted_score)
                .slice(0, 10);
            
            displayTopCandidates(jobId, jobMatches);
        }
    } catch (error) {
        console.error('Error:', error);
    }
}

// Display top candidates
function displayTopCandidates(jobId, matches) {
    const container = document.getElementById(`topCandidates${jobId}`);
    
    if (matches.length === 0) {
        container.innerHTML = '<p class="text-muted">No candidates matched yet. Generate matches first.</p>';
        return;
    }
    
    let html = '<h6 class="mt-3">Top 10 Candidates:</h6><div class="table-responsive"><table class="table table-sm table-hover">';
    html += '<thead><tr><th>Rank</th><th>Candidate</th><th>Score</th><th>Skills</th><th>Actions</th></tr></thead><tbody>';
    
    matches.forEach((match, index) => {
        const scoreClass = match.adjusted_score >= 75 ? 'success' : match.adjusted_score >= 50 ? 'warning' : 'secondary';
        html += `
            <tr>
                <td><strong>#${index + 1}</strong></td>
                <td>${match.candidate_name || 'Candidate'}</td>
                <td><span class="badge bg-${scoreClass}">${match.adjusted_score.toFixed(1)}%</span></td>
                <td><small>${match.matched_skills.slice(0, 3).join(', ')}${match.matched_skills.length > 3 ? '...' : ''}</small></td>
                <td>
                    <button class="btn btn-xs btn-success" onclick="submitFeedback(${match.id}, 'shortlisted')">Shortlist</button>
                    <button class="btn btn-xs btn-primary" onclick="downloadReport(${match.id})">Report</button>
                </td>
            </tr>
        `;
    });
    
    html += '</tbody></table></div>';
    container.innerHTML = html;
}

// View all matches for a specific job
async function viewJobMatches(jobId) {
    try {
        const response = await fetch(`${API_URL}/matches?limit=100`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            const allMatches = await response.json();
            const jobMatches = allMatches.filter(m => m.job_id === jobId);
            displayMatches(jobMatches);
            document.getElementById('matchesList').scrollIntoView({ behavior: 'smooth' });
        }
    } catch (error) {
        console.error('Error:', error);
    }
}

// Load applied jobs (for candidates)
async function loadAppliedJobs() {
    try {
        const response = await fetch(`${API_URL}/matches?limit=100`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            const matches = await response.json();
            displayAppliedJobs(matches);
        }
    } catch (error) {
        console.error('Error:', error);
    }
}

// Display applied jobs
function displayAppliedJobs(matches) {
    const container = document.getElementById('appliedJobsList');
    
    if (!container) return;
    
    if (matches.length === 0) {
        container.innerHTML = '<p class="text-muted">You haven\'t applied to any jobs yet.</p>';
        return;
    }
    
    // Get unique jobs with application status
    const appliedJobs = {};
    matches.forEach(match => {
        if (!appliedJobs[match.job_id]) {
            appliedJobs[match.job_id] = {
                job_title: match.job_title,
                score: match.adjusted_score,
                match_id: match.id,
                applied: false
            };
        }
    });
    
    // Check which ones have feedback (applied)
    matches.forEach(match => {
        if (appliedJobs[match.job_id]) {
            appliedJobs[match.job_id].applied = true; // Assume if match exists, they've seen it
        }
    });
    
    let html = '<h5>My Job Applications</h5><div class="list-group">';
    
    Object.values(appliedJobs).forEach(job => {
        const scoreClass = job.score >= 75 ? 'success' : job.score >= 50 ? 'warning' : 'secondary';
        html += `
            <div class="list-group-item">
                <div class="d-flex w-100 justify-content-between">
                    <h6 class="mb-1">${job.job_title}</h6>
                    <span class="badge bg-${scoreClass}">${job.score.toFixed(1)}%</span>
                </div>
                <p class="mb-1">
                    <small class="text-muted">Match Score: ${job.score.toFixed(1)}%</small>
                </p>
                <button class="btn btn-sm btn-primary" onclick="downloadReport(${job.match_id})">
                    View Detailed Report
                </button>
            </div>
        `;
    });
    
    html += '</div>';
    container.innerHTML = html;
}

function displayMatches(matches) {
    const matchesList = document.getElementById('matchesList');
    
    if (matches.length === 0) {
        matchesList.innerHTML = '<p>No matches found. Try generating matches first.</p>';
        return;
    }
    
    let html = '<div class="list-group">';
    
    matches.forEach(match => {
        const scoreClass = match.adjusted_score >= 75 ? 'success' : match.adjusted_score >= 50 ? 'warning' : 'danger';
        const displayName = currentUser.user_type === 'candidate' ? match.job_title : match.candidate_name;
        
        html += `
            <div class="list-group-item">
                <div class="d-flex w-100 justify-content-between">
                    <h5 class="mb-1">${displayName}</h5>
                    <span class="badge bg-${scoreClass}">${match.adjusted_score.toFixed(1)}%</span>
                </div>
                <p class="mb-1">
                    <strong>Skills Match:</strong> ${(match.skill_score * 100).toFixed(1)}% | 
                    <strong>Experience:</strong> ${(match.experience_score * 100).toFixed(1)}% | 
                    <strong>Education:</strong> ${(match.education_score * 100).toFixed(1)}%
                </p>
                <small>
                    <strong>Matched Skills:</strong> ${match.matched_skills.slice(0, 5).join(', ')}
                    ${match.matched_skills.length > 5 ? '...' : ''}
                </small><br>
                <small class="text-danger">
                    <strong>Missing Skills:</strong> ${match.missing_skills.slice(0, 5).join(', ')}
                    ${match.missing_skills.length > 5 ? '...' : ''}
                </small>
                <div class="mt-2">
                    <button class="btn btn-sm btn-primary" onclick="downloadReport(${match.id})">Download Report</button>
                    ${currentUser.user_type === 'recruiter' ? `
                        <button class="btn btn-sm btn-success" onclick="submitFeedback(${match.id}, 'shortlisted')">Shortlist</button>
                        <button class="btn btn-sm btn-danger" onclick="submitFeedback(${match.id}, 'rejected')">Reject</button>
                    ` : `
                        <button class="btn btn-sm btn-success" onclick="submitFeedback(${match.id}, 'applied')">Applied</button>
                    `}
                </div>
            </div>
        `;
    });
    
    html += '</div>';
    matchesList.innerHTML = html;
}

// Feedback
async function submitFeedback(matchId, action) {
    try {
        const response = await fetch(`${API_URL}/feedback`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({
                match_id: matchId,
                action: action
            })
        });
        
        if (response.ok) {
            alert('Feedback submitted!');
            viewMatches();
        } else {
            alert('Failed to submit feedback.');
        }
    } catch (error) {
        console.error('Error:', error);
    }
}

// Download report
async function downloadReport(matchId) {
    try {
        const response = await fetch(`${API_URL}/reports/match/${matchId}`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `match_report_${matchId}.pdf`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
        } else {
            alert('Failed to generate report.');
        }
    } catch (error) {
        console.error('Error:', error);
    }
}

// Improvement suggestions
async function getImprovementSuggestions() {
    try {
        const response = await fetch(`${API_URL}/suggestions/improve`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            displaySuggestions(data.suggestions);
        } else {
            alert('Failed to get suggestions.');
        }
    } catch (error) {
        console.error('Error:', error);
    }
}

function displaySuggestions(suggestions) {
    if (suggestions.length === 0) {
        alert('No suggestions available. Upload a resume and generate matches first.');
        return;
    }
    
    let message = 'Top Skills to Improve Your Match Scores:\n\n';
    suggestions.forEach((s, i) => {
        message += `${i + 1}. ${s.skill} (+${s.projected_lift.toFixed(1)}%)\n`;
    });
    
    alert(message);
}

// Chatbot
async function handleChat(e) {
    e.preventDefault();
    
    const input = document.getElementById('chatInput');
    const message = input.value.trim();
    
    if (!message) return;
    
    // Display user message
    addChatMessage('You', message, 'user');
    input.value = '';
    
    try {
        const response = await fetch(`${API_URL}/chatbot`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({
                message: message,
                user_id: currentUser.id
            })
        });
        
        if (response.ok) {
            const data = await response.json();
            addChatMessage('Assistant', data.response, 'bot');
        } else {
            addChatMessage('Assistant', 'Sorry, I encountered an error.', 'bot');
        }
    } catch (error) {
        console.error('Error:', error);
        addChatMessage('Assistant', 'Sorry, I encountered an error.', 'bot');
    }
}

function addChatMessage(sender, message, type) {
    const chatMessages = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `mb-2 ${type === 'user' ? 'text-end' : ''}`;
    messageDiv.innerHTML = `
        <strong>${sender}:</strong> ${message}
    `;
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// ATS Resume Checker
async function checkATSCompliance() {
    try {
        const response = await fetch(`${API_URL}/ats-check`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            displayATSResults(data);
        } else {
            const error = await response.json();
            alert(error.detail || 'Failed to check ATS compliance');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Failed to check ATS compliance');
    }
}

function displayATSResults(data) {
    const resultsSection = document.getElementById('atsResultsSection');
    const resultsDiv = document.getElementById('atsResults');
    
    // Show section
    resultsSection.classList.remove('d-none');
    
    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth' });
    
    // Determine score color
    let scoreColor = 'danger';
    if (data.overall_score >= 80) scoreColor = 'success';
    else if (data.overall_score >= 60) scoreColor = 'warning';
    
    let html = `
        <div class="text-center mb-4">
            <h2 class="display-4 text-${scoreColor}">${data.overall_score}%</h2>
            <p class="lead">${data.ats_friendly ? '✅ ATS Friendly' : '⚠️ Needs Improvement'}</p>
        </div>
        
        <div class="row mb-4">
            <div class="col-md-12">
                <h5>Category Scores</h5>
                <div class="row">
    `;
    
    // Display category scores
    for (const [category, score] of Object.entries(data.category_scores)) {
        const categoryColor = score >= 80 ? 'success' : score >= 60 ? 'warning' : 'danger';
        const categoryName = category.replace('_', ' ').split(' ').map(w => w.charAt(0).toUpperCase() + w.slice(1)).join(' ');
        
        html += `
            <div class="col-md-4 mb-3">
                <div class="card">
                    <div class="card-body text-center">
                        <h6>${categoryName}</h6>
                        <h4 class="text-${categoryColor}">${score}%</h4>
                        <div class="progress" style="height: 10px;">
                            <div class="progress-bar bg-${categoryColor}" role="progressbar" 
                                 style="width: ${score}%" aria-valuenow="${score}" 
                                 aria-valuemin="0" aria-valuemax="100"></div>
                        </div>
                    </div>
                </div>
            </div>
        `;
    }
    
    html += `
                </div>
            </div>
        </div>
    `;
    
    // Display strengths
    if (data.strengths && data.strengths.length > 0) {
        html += `
            <div class="mb-4">
                <h5 class="text-success">✅ Strengths</h5>
                <ul class="list-group">
        `;
        data.strengths.forEach(strength => {
            html += `<li class="list-group-item list-group-item-success">${strength}</li>`;
        });
        html += `
                </ul>
            </div>
        `;
    }
    
    // Display suggestions
    if (data.suggestions && data.suggestions.length > 0) {
        html += `
            <div class="mb-4">
                <h5 class="text-warning">💡 Suggestions for Improvement</h5>
                <ul class="list-group">
        `;
        data.suggestions.forEach(suggestion => {
            html += `<li class="list-group-item list-group-item-warning">${suggestion}</li>`;
        });
        html += `
                </ul>
            </div>
        `;
    }
    
    // Display missing elements
    if (data.missing_elements && data.missing_elements.length > 0) {
        html += `
            <div class="mb-4">
                <h5 class="text-danger">❌ Missing Elements</h5>
                <ul class="list-group">
        `;
        data.missing_elements.forEach(element => {
            html += `<li class="list-group-item list-group-item-danger">${element}</li>`;
        });
        html += `
                </ul>
            </div>
        `;
    }
    
    // Display improvement plan
    if (data.improvement_plan && data.improvement_plan.length > 0) {
        html += `
            <div class="mb-4">
                <h5>📈 Improvement Plan to Reach 100%</h5>
                <div class="table-responsive">
                    <table class="table table-striped">
                        <thead>
                            <tr>
                                <th>Category</th>
                                <th>Current Score</th>
                                <th>Potential Gain</th>
                                <th>Priority</th>
                            </tr>
                        </thead>
                        <tbody>
        `;
        
        data.improvement_plan.forEach(item => {
            const priorityColor = item.priority === 'High' ? 'danger' : item.priority === 'Medium' ? 'warning' : 'info';
            html += `
                <tr>
                    <td>${item.category}</td>
                    <td>${item.current_score}%</td>
                    <td>+${item.potential_gain.toFixed(1)}%</td>
                    <td><span class="badge bg-${priorityColor}">${item.priority}</span></td>
                </tr>
            `;
        });
        
        html += `
                        </tbody>
                    </table>
                </div>
            </div>
        `;
    }
    
    // Add tips
    html += `
        <div class="alert alert-info">
            <h6>💡 Quick Tips to Improve Your ATS Score:</h6>
            <ul class="mb-0">
                <li>Use standard section headers (Experience, Education, Skills)</li>
                <li>Include quantifiable achievements with numbers and percentages</li>
                <li>List 10-15 relevant technical and soft skills</li>
                <li>Use action verbs (achieved, managed, led, developed)</li>
                <li>Keep formatting simple - avoid tables, text boxes, and graphics</li>
                <li>Include contact information at the top (email, phone, LinkedIn)</li>
                <li>Keep resume length to 1-2 pages (400-800 words)</li>
            </ul>
        </div>
    `;
    
    resultsDiv.innerHTML = html;
}

