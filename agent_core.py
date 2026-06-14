import time
import os
from dotenv import load_dotenv

from job_searcher import fetch_jobs
from email_drafter import draft_email, draft_linkedin_message, tailor_latex_resume
from email_sender import send_email
from database import has_applied, log_application

load_dotenv()

MAX_DAILY_JOBS = 5 # Reduced for web test

def run_job_hunt_agent_stream(job_role: str, location: str, resume_text: str, sender_email: str, app_password: str, sender_name: str = "Candidate", experience: str = "", latex_code: str = ""):
    """
    Generator function that runs the agent logic and yields SSE formatted logs.
    """
    yield f"data: --- Starting AI Job Hunt Agent Session ---\n\n"
    
    if not resume_text:
        yield f"data: Error: No resume provided. Aborting.\n\n"
        return

    query = f"{job_role} {experience} experience" if experience else job_role
    yield f"data: Fetching jobs for '{query}' in '{location}'...\n\n"
    jobs = fetch_jobs(target_titles=query, target_location=location)
    
    if not jobs:
        yield f"data: No jobs found for '{job_role}'. Try a different role.\n\n"
        return
        
    yield f"data: Found {len(jobs)} potential jobs. Processing up to {MAX_DAILY_JOBS}...\n\n"

    emails_sent_today = 0

    for job in jobs:
        if emails_sent_today >= MAX_DAILY_JOBS:
            yield f"data: Reached limit of {MAX_DAILY_JOBS} emails for this session.\n\n"
            break

        job_id = job.get('id')
        title = job.get('title', 'Unknown Title')
        company = job.get('company', 'Unknown Company')
        description = job.get('description', '')
        recipient_email = job.get('recipient_email')
        
        if has_applied(job_id):
            yield f"data: Skipping {title} at {company} - already applied.\n\n"
            continue
            
        yield f"data: \n\n"
        yield f"data: Processing: {title} at {company}\n\n"

        if recipient_email:
            # Workflow A: Email Found -> Direct Application
            
            tailored_latex = ""
            if latex_code:
                yield f"data: Tailoring LaTeX resume code for {company}...\n\n"
                tailored_latex = tailor_latex_resume(latex_code, title, company, description)
            
            yield f"data: Drafting professional email via AI...\n\n"
            email_body = draft_email(resume_text, title, company, description, sender_name=sender_name)
            
            subject = f"Application for {title} - {sender_name}"
            yield f"data: Sending application to {recipient_email}...\n\n"
            
            success = send_email(
                to_email=recipient_email, 
                subject=subject, 
                body=email_body, 
                sender_email=sender_email, 
                app_password=app_password, 
                sender_name=sender_name
            )
            
            if success:
                log_application(job_id, company, title, recipient_email)
                emails_sent_today += 1
                yield f"data: Successfully processed application for {company}.\n\n"
                
                # Send Status Update to User
                update_subject = f"Agent Update: Applied to {title} at {company}"
                update_body = f"I have successfully applied for the {title} role at {company}.\n\nApplication sent to: {recipient_email}\n\nHere is the email I sent:\n\n{email_body}"
                
                if tailored_latex:
                    update_body += f"\n\n---\n\nHere is your tailored LaTeX resume code for this job. You can compile it on Overleaf:\n\n{tailored_latex}"
                
                send_email(
                    to_email=sender_email, # Send to user
                    subject=update_subject, 
                    body=update_body, 
                    sender_email=sender_email, 
                    app_password=app_password, 
                    sender_name="Your AI Agent"
                )
                time.sleep(2)
            else:
                yield f"data: Failed to send email for {company}. Check your App Password.\n\n"

        else:
            # Workflow B: No Email Found -> Draft LinkedIn Message
            yield f"data: No direct email found. Drafting LinkedIn message instead...\n\n"
            linkedin_msg = draft_linkedin_message(resume_text, title, company, sender_name=sender_name)
            
            # Send the drafted message to the user
            
            tailored_latex = ""
            if latex_code:
                yield f"data: Tailoring LaTeX resume code for {company}...\n\n"
                tailored_latex = tailor_latex_resume(latex_code, title, company, description)

            apply_link = job.get('apply_link', 'No link provided')
            update_subject = f"Agent Update: Action Required for {title} at {company}"
            update_body = f"I found a great role for you: {title} at {company}.\n\nApply Link: {apply_link}\n\nI couldn't find a direct email, but here is a drafted message you can copy/paste to the hiring manager on LinkedIn:\n\n---\n{linkedin_msg}\n---"
            
            if tailored_latex:
                update_body += f"\n\n---\n\nHere is your tailored LaTeX resume code for this job. You can compile it on Overleaf:\n\n{tailored_latex}"
            
            yield f"data: Sending LinkedIn draft to your inbox...\n\n"
            success = send_email(
                to_email=sender_email, # Send to user
                subject=update_subject, 
                body=update_body, 
                sender_email=sender_email, 
                app_password=app_password, 
                sender_name="Your AI Agent"
            )
            
            if success:
                log_application(job_id, company, title, "user_notified_linkedin")
                emails_sent_today += 1
                yield f"data: Draft sent to your inbox. Please apply manually.\n\n"
                time.sleep(2)
            else:
                yield f"data: Failed to send notification email. Check your App Password.\n\n"

        yield f"data: Total processed today: {emails_sent_today}/{MAX_DAILY_JOBS}\n\n"

    yield f"data: --- Session Complete ---\n\n"
    yield f"data: [DONE]\n\n"
