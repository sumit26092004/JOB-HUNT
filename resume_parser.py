import os
import PyPDF2
from dotenv import load_dotenv

load_dotenv()

def read_resume() -> str:
    """
    Reads the resume file based on the RESUME_FILE_PATH in .env.
    Supports .txt and .pdf formats.
    """
    file_path = os.getenv("RESUME_FILE_PATH", "resume.txt")
    
    if not os.path.exists(file_path):
        print(f"Warning: Resume file not found at {file_path}. Using mock resume.")
        return get_mock_resume()

    ext = os.path.splitext(file_path)[1].lower()

    try:
        if ext == '.pdf':
            return read_pdf(file_path)
        elif ext == '.txt':
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        else:
            print(f"Error: Unsupported resume format {ext}. Please use .txt or .pdf.")
            return ""
    except Exception as e:
        print(f"Error reading resume: {e}")
        return ""

def read_pdf(file_path: str) -> str:
    """Extracts text from a PDF file."""
    text = ""
    with open(file_path, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
    return text

def get_mock_resume() -> str:
    """Returns a mock resume for testing purposes."""
    return """
    Jane Doe
    Software Engineer
    Email: jane.doe@mockemail.com
    
    Experience:
    - 4 years of experience as a Backend Python Developer.
    - Built scalable APIs using FastAPI and Django.
    - Integrated various LLMs including OpenAI and Gemini into enterprise applications.
    - Strong understanding of SQL, Docker, and AWS.
    
    Education:
    B.S. in Computer Science, State University
    """
