import smtplib
from email.message import EmailMessage
import os
from dotenv import load_dotenv

load_dotenv()

def send_email(to_email: str, subject: str, body: str, sender_email: str = None, app_password: str = None, sender_name: str = None) -> bool:
    """
    Sends an email using SMTP (Gmail).
    Returns True if successful, False otherwise.
    """
    if sender_email is None:
        sender_email = os.getenv("SENDER_EMAIL")
    if app_password is None:
        app_password = os.getenv("EMAIL_APP_PASSWORD")
    if sender_name is None:
        sender_name = os.getenv("SENDER_NAME", "Job Applicant")
        
    is_dry_run = os.getenv("DRY_RUN", "True").lower() in ("true", "1", "yes")

    if not to_email:
        print("Warning: No recipient email provided. Skipping.")
        return False

    if is_dry_run:
        print("\n--- DRY RUN: Email not actually sent ---")
        print(f"To: {to_email}")
        print(f"Subject: {subject}")
        print(f"Body:\n{body}")
        print("----------------------------------------\n")
        return True # Return true so the tracker logs it during dry runs

    if not sender_email or sender_email == "your_email@gmail.com":
        print("Error: SENDER_EMAIL is not configured in .env")
        return False
        
    if not app_password or app_password == "your_16_char_app_password_here":
        print("Error: EMAIL_APP_PASSWORD is not configured in .env")
        return False

    msg = EmailMessage()
    msg.set_content(body)
    msg['Subject'] = subject
    msg['From'] = f"{sender_name} <{sender_email}>"
    msg['To'] = to_email

    try:
        # Assuming Gmail SMTP. For other providers, port and server might change.
        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(sender_email, app_password)
        server.send_message(msg)
        server.quit()
        print(f"Successfully sent email to {to_email}")
        return True
    except smtplib.SMTPAuthenticationError:
        print("Error: Authentication failed. Please check your Email and App Password.")
        return False
    except Exception as e:
        print(f"Error sending email to {to_email}: {e}")
        return False
