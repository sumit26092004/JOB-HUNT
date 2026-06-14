import os
import requests
import json
from dotenv import load_dotenv
from typing import List, Dict, Optional

load_dotenv()

def fetch_jobs(target_titles: str = None, target_location: str = None) -> List[Dict]:
    """
    Fetches job listings using the configured API.
    Returns a list of dictionaries containing job details.
    """
    api_key = os.getenv("JOB_SEARCH_API_KEY")
    provider = os.getenv("JOB_SEARCH_PROVIDER", "jsearch")
    
    if target_titles is None:
        target_titles = os.getenv("TARGET_JOB_TITLES", "Software Engineer")
    if target_location is None:
        target_location = os.getenv("TARGET_LOCATION", "Remote")

    if not api_key or api_key == "your_job_search_api_key_here":
        print("Warning: JOB_SEARCH_API_KEY not set. Returning mock jobs for testing.")
        return get_mock_jobs()

    if provider == "jsearch":
        return fetch_jsearch_jobs(api_key, target_titles, target_location)
    else:
        print(f"Warning: Unsupported provider {provider}. Returning mock jobs.")
        return get_mock_jobs()

import re

def extract_email(text: str) -> Optional[str]:
    """Tries to find an email address in the job description text."""
    if not text:
        return None
    match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
    return match.group(0) if match else None

def fetch_jsearch_jobs(api_key: str, query: str, location: str) -> List[Dict]:
    """Fetches jobs using the JSearch RapidAPI."""
    url = "https://jsearch.p.rapidapi.com/search"
    full_query = f"{query} in {location}"
    
    # We pull 5 pages (50 jobs) so the agent has a large pool to sift through
    # and find jobs you haven't applied to yet.
    querystring = {"query": full_query, "page": "1", "num_pages": "5"}
    
    headers = {
        "X-RapidAPI-Key": api_key,
        "X-RapidAPI-Host": "jsearch.p.rapidapi.com"
    }

    try:
        response = requests.get(url, headers=headers, params=querystring)
        response.raise_for_status()
        data = response.json()
        
        jobs = []
        for item in data.get('data', []):
            company_name = item.get("employer_name", "Unknown")
            description = item.get("job_description", "")
            
            # 1. Try to find an email hidden in the job description
            recipient_email = extract_email(description)
                
            job = {
                "id": item.get("job_id"),
                "title": item.get("job_title"),
                "company": company_name,
                "description": description,
                "apply_link": item.get("job_apply_link"),
                "recipient_email": recipient_email
            }
            jobs.append(job)
        return jobs
    except Exception as e:
        print(f"Error fetching jobs from JSearch: {e}")
        return []

def get_mock_jobs() -> List[Dict]:
    """Returns mock job data for testing."""
    return [
        {
            "id": "mock_job_001",
            "title": "Senior Python Developer",
            "company": "Tech Innovators Inc.",
            "description": "We are looking for a Senior Python Developer with experience in building scalable backend systems, APIs, and AI integrations. You must have strong problem-solving skills and experience with cloud platforms like AWS or GCP.",
            "apply_link": "https://example.com/apply/1",
            "recipient_email": "hiring@techinnovators.mock"
        },
        {
            "id": "mock_job_002",
            "title": "AI Agent Engineer",
            "company": "FutureAI Solutions",
            "description": "Join us to build the next generation of autonomous AI agents. Strong Python skills, experience with LLMs (OpenAI, Gemini), and prompt engineering are required. Remote work is supported.",
            "apply_link": "https://example.com/apply/2",
            "recipient_email": "recruiters@futureai.mock"
        }
    ]
