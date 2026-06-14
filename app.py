from flask import Flask, render_template, request, redirect, url_for, session, Response, flash
import os
import uuid
from auth import register_user, validate_user
from agent_core import run_job_hunt_agent_stream
from resume_parser import read_pdf

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Directory to temporarily store uploaded resumes before processing
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# In-memory storage for large data to avoid 4KB Flask cookie limit
USER_DATA = {}

@app.route('/', methods=['GET', 'POST'])
def index():
    if 'user' in session:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        action = request.form.get('action')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if action == 'signup':
            if register_user(email, password):
                flash("Signup successful! Please log in.", "success")
            else:
                flash("Email already registered.", "error")
        elif action == 'login':
            if validate_user(email, password):
                session['user'] = email
                session['app_password'] = password
                return redirect(url_for('dashboard'))
            else:
                flash("Invalid credentials.", "error")
                
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('index'))
    return render_template('dashboard.html', user_email=session['user'])

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/apply', methods=['POST'])
def apply():
    if 'user' not in session:
        return {"error": "Unauthorized"}, 401
        
    job_role = request.form.get('job_role')
    location = request.form.get('location', 'Remote')
    experience = request.form.get('experience', '')
    sender_name = request.form.get('sender_name', 'Candidate')
    latex_code = request.form.get('latex_code', '')
    resume_file = request.files.get('resume')
    
    if not job_role:
        return {"error": "Job role is required"}, 400
        
    if not resume_file and not latex_code:
        return {"error": "Either a resume file or LaTeX code is required"}, 400
        
    resume_text = ""
    if resume_file and resume_file.filename != '':
        filename = resume_file.filename
        ext = os.path.splitext(filename)[1].lower()
        
        temp_path = os.path.join(UPLOAD_FOLDER, f"{uuid.uuid4()}{ext}")
        resume_file.save(temp_path)
        
        try:
            if ext == '.pdf':
                resume_text = read_pdf(temp_path)
            elif ext == '.txt':
                with open(temp_path, 'r', encoding='utf-8') as f:
                    resume_text = f.read()
            else:
                return {"error": "Invalid file type. Only PDF and TXT are supported."}, 400
        finally:
            # Clean up
            if os.path.exists(temp_path):
                os.remove(temp_path)
    
    # If they only provided latex_code, use that as the resume text for drafting emails
    if not resume_text and latex_code:
        resume_text = latex_code
            
    # We store the large data in server memory to avoid blowing up the 4KB browser cookie limit
    USER_DATA[session['user']] = {
        'job_role': job_role,
        'location': location,
        'experience': experience,
        'sender_name': sender_name,
        'resume_text': resume_text,
        'latex_code': latex_code
    }
    
    return {"status": "started"}

@app.route('/stream')
def stream():
    if 'user' not in session:
        return Response("data: Unauthorized\n\n", mimetype='text/event-stream')
        
    email = session.get('user')
    password = session.get('app_password')
    
    user_data = USER_DATA.get(email, {})
    job_role = user_data.get('job_role')
    location = user_data.get('location')
    experience = user_data.get('experience', '')
    resume_text = user_data.get('resume_text')
    latex_code = user_data.get('latex_code', '')
    sender_name = user_data.get('sender_name', 'Candidate')
    
    if not all([job_role, email, password]):
        return Response("data: Missing parameters to start.\n\n", mimetype='text/event-stream')
        
    if not resume_text and not latex_code:
        return Response("data: Missing resume text or LaTeX code.\n\n", mimetype='text/event-stream')
        
    # Send the generator output as SSE
    return Response(
        run_job_hunt_agent_stream(
            job_role=job_role,
            location=location,
            resume_text=resume_text,
            sender_email=email,
            app_password=password,
            sender_name=sender_name,
            experience=experience,
            latex_code=latex_code
        ), 
        mimetype='text/event-stream'
    )

if __name__ == '__main__':
    app.run(debug=True, port=5000)
