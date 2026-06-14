import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

def draft_email(resume_text: str, job_title: str, company: str, job_description: str, sender_name: str = None) -> str:
    """
    Drafts a personalized cold email using an LLM via OpenRouter based on the resume and job description.
    """
    # Try OPENROUTER_API_KEY first, fallback to GEMINI_API_KEY if that's what's set
    api_key = os.getenv("OPENROUTER_API_KEY") or os.getenv("GEMINI_API_KEY")
    if sender_name is None:
        sender_name = os.getenv("SENDER_NAME", "[Your Name]")
    
    if not api_key or "your_" in api_key:
        print("Warning: API Key not set. Generating a mock template email.")
        return get_mock_email(job_title, company, sender_name)

    try:
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
        )
        
        prompt = f"""
        You are an expert career coach and copywriter. Your task is to write a highly tailored, concise, and professional cold email to a hiring manager or recruiter.
        
        My Resume:
        {resume_text}
        
        Job Title: {job_title}
        Company: {company}
        Job Description: {job_description}
        
        Instructions:
        1. Keep the email under 150 words. It must be very concise.
        2. Hook the reader immediately.
        3. Highlight 1 or 2 specific achievements from my resume that directly align with the requirements in the job description.
        4. Maintain a professional, confident, yet humble tone.
        5. Do not invent any experience not found in my resume.
        6. End with a soft call to action (e.g., asking for a brief chat).
        7. The email should start with "Hi Hiring Team," or similar, and end with "Best regards, \n{sender_name}".
        8. Output ONLY the email body (do not include subject lines or introductory conversational text from the AI).
        """
        
        # Use a free model from OpenRouter by default
        model = os.getenv("OPENROUTER_MODEL", "google/gemini-2.5-flash-free")
        
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
        )
        
        return response.choices[0].message.content.strip()
        
    except Exception as e:
        print(f"Error generating email with OpenRouter: {e}")
        return get_mock_email(job_title, company, sender_name)

def get_mock_email(job_title: str, company: str, sender_name: str) -> str:
    """Returns a mock email if API is not configured or fails."""
    return f"""Hi Hiring Team at {company},

I'm reaching out to express my strong interest in the {job_title} role. With my background in software engineering and building scalable systems, I am confident I could add value to your team quickly. 

I've successfully integrated complex APIs and built robust backend architectures, which aligns perfectly with the requirements mentioned in the job description.

I would love to learn more about the challenges your team is currently facing and discuss how my skills could be a good fit. Are you open to a brief chat next week?

Best regards,
{sender_name}"""

def draft_linkedin_message(resume_text: str, job_title: str, company: str, sender_name: str = None) -> str:
    """
    Drafts a short, punchy LinkedIn connection message using an LLM via OpenRouter.
    """
    api_key = os.getenv("OPENROUTER_API_KEY") or os.getenv("GEMINI_API_KEY")
    if sender_name is None:
        sender_name = os.getenv("SENDER_NAME", "[Your Name]")
    
    if not api_key or "your_" in api_key:
        return f"Hi! I saw the {job_title} opening at {company} and would love to connect to learn more. - {sender_name}"

    try:
        from openai import OpenAI
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
        )
        
        prompt = f"""
        You are an expert career networking coach. Write a very short LinkedIn connection request message (under 300 characters).
        
        My Resume: {resume_text[:1000]} # sending just a snippet for context
        
        Target Job: {job_title} at {company}
        
        Instructions:
        1. Keep it extremely brief (under 300 characters).
        2. Mention the specific role and company.
        3. Be professional but conversational.
        4. Do NOT include subject lines or conversational filler from the AI.
        5. Sign off with: - {sender_name}
        """
        
        model = os.getenv("OPENROUTER_MODEL", "google/gemini-2.5-flash-free")
        
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
        )
        
        return response.choices[0].message.content.strip()
        
    except Exception as e:
        print(f"Error generating LinkedIn message: {e}")
        return f"Hi! I saw the {job_title} opening at {company} and would love to connect. - {sender_name}"

def tailor_latex_resume(latex_code: str, job_title: str, company: str, job_description: str) -> str:
    """
    Tailors a LaTeX resume code to match a specific job description using the LLM.
    """
    api_key = os.getenv("OPENROUTER_API_KEY") or os.getenv("GEMINI_API_KEY")
    
    if not api_key or "your_" in api_key:
        return latex_code  # Fallback to original if no API key
        
    try:
        from openai import OpenAI
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
        )
        
        prompt = f"""
        You are an expert technical resume writer. I am going to give you my raw LaTeX resume code, and a job description.
        Your task is to subtly modify the LaTeX code to highlight skills and experiences that match the job description.
        
        Rules:
        1. DO NOT break the LaTeX syntax. Ensure it can still compile perfectly.
        2. Keep the overall structure identical. Just tweak bullet points, reorder skills, or adjust wording to align with the job keywords.
        3. Do not invent completely fake experiences, just frame existing ones better.
        4. ONLY return the raw LaTeX code. Do not include markdown formatting like ```latex or any conversational filler.
        
        Target Job: {job_title} at {company}
        Job Description Snippet: {job_description[:1500]}
        
        Raw LaTeX Resume:
        {latex_code}
        """
        
        model = os.getenv("OPENROUTER_MODEL", "google/gemini-2.5-flash-free")
        
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3, # Low temperature for code stability
        )
        
        tailored_code = response.choices[0].message.content.strip()
        # Clean up markdown if the AI mistakenly included it
        if tailored_code.startswith("```latex"):
            tailored_code = tailored_code[8:]
        if tailored_code.startswith("```"):
            tailored_code = tailored_code[3:]
        if tailored_code.endswith("```"):
            tailored_code = tailored_code[:-3]
            
        return tailored_code.strip()
        
    except Exception as e:
        print(f"Error tailoring LaTeX resume: {e}")
        return latex_code

