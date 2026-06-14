import time
import schedule
import os
from dotenv import load_dotenv

from job_searcher import fetch_jobs
from resume_parser import read_resume
from email_drafter import draft_email
from email_sender import send_email
from database import has_applied, log_application

load_dotenv()

# We want to limit sending to exactly what the user requested, e.g., 20 jobs/day.
MAX_DAILY_JOBS = 20

def run_job_hunt_agent():
    print("\n--- Starting AI Job Hunt Agent Session ---")
    
    # 1. Read Resume
    print("Reading resume...")
    resume_text = read_resume()
    if not resume_text:
        print("Error: Could not read resume. Aborting session.")
        return

    # 2. Fetch Jobs
    print("Fetching jobs...")
    jobs = fetch_jobs()
    
    if not jobs:
        print("No jobs found in this run.")
        return
        
    print(f"Found {len(jobs)} potential jobs.")

    emails_sent_today = 0

    # 3. Process each job
    for job in jobs:
        if emails_sent_today >= MAX_DAILY_JOBS:
            print(f"Reached daily limit of {MAX_DAILY_JOBS} emails. Stopping for today.")
            break

        job_id = job.get('id')
        title = job.get('title', 'Unknown Title')
        company = job.get('company', 'Unknown Company')
        description = job.get('description', '')
        recipient_email = job.get('recipient_email')
        
        # In reality, many job APIs don't return an email. 
        # For the sake of this agent, if no email is found, we might skip or use a generic one.
        # Here we skip if we strictly need an email to send a cold email.
        if not recipient_email:
            print(f"Skipping {title} at {company} - no recipient email found.")
            continue

        if has_applied(job_id):
            print(f"Skipping {title} at {company} - already applied.")
            continue
            
        print(f"\nProcessing: {title} at {company}")
        
        # 4. Draft Email
        print("Drafting personalized email via AI...")
        email_body = draft_email(resume_text, title, company, description)
        
        # 5. Send Email
        subject = f"Application for {title} - {os.getenv('SENDER_NAME', 'Candidate')}"
        print(f"Sending email to {recipient_email}...")
        
        success = send_email(to_email=recipient_email, subject=subject, body=email_body)
        
        # 6. Log Application
        if success:
            log_application(job_id, company, title, recipient_email)
            emails_sent_today += 1
            print(f"Successfully processed application for {company}. Total today: {emails_sent_today}/{MAX_DAILY_JOBS}")
            
            # Sleep a bit to avoid hitting API rate limits
            time.sleep(5)
        else:
            print(f"Failed to send email for {company}.")

    print("--- Session Complete ---\n")

def main():
    print("AI Job Hunt Agent Initialized.")
    print(f"Dry Run Mode: {os.getenv('DRY_RUN', 'True')}")
    
    # Run once immediately on startup
    run_job_hunt_agent()
    
    # Then schedule to run every day at a specific time (e.g., 9:00 AM)
    # You can change the time below as needed.
    schedule_time = "09:00"
    print(f"Agent scheduled to run daily at {schedule_time}.")
    
    schedule.every().day.at(schedule_time).do(run_job_hunt_agent)
    
    # Keep the script running
    try:
        while True:
            schedule.run_pending()
            time.sleep(60) # Wait a minute before checking schedule again
    except KeyboardInterrupt:
        print("\nAgent stopped by user.")

if __name__ == "__main__":
    main()
