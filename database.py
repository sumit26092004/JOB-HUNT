import os
from datetime import datetime

# Check if we should use Postgres (Cloud) or SQLite (Local)
DATABASE_URL = os.getenv("DATABASE_URL")
DB_NAME = "jobs.db"

def get_connection():
    if DATABASE_URL:
        import psycopg2
        return psycopg2.connect(DATABASE_URL)
    else:
        import sqlite3
        return sqlite3.connect(DB_NAME)

def init_db():
    """Initializes the database and creates necessary tables."""
    conn = get_connection()
    cursor = conn.cursor()
    
    if DATABASE_URL:
        # PostgreSQL syntax
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS applications (
                id SERIAL PRIMARY KEY,
                job_id TEXT UNIQUE,
                company_name TEXT,
                job_title TEXT,
                recipient_email TEXT,
                applied_at TIMESTAMP
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                email TEXT PRIMARY KEY,
                password TEXT
            )
        ''')
    else:
        # SQLite syntax
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id TEXT UNIQUE,
                company_name TEXT,
                job_title TEXT,
                recipient_email TEXT,
                applied_at TIMESTAMP
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                email TEXT PRIMARY KEY,
                password TEXT
            )
        ''')
        
    conn.commit()
    conn.close()

def has_applied(job_id: str) -> bool:
    """Checks if we have already applied to a specific job ID."""
    conn = get_connection()
    cursor = conn.cursor()
    
    query = 'SELECT 1 FROM applications WHERE job_id = %s' if DATABASE_URL else 'SELECT 1 FROM applications WHERE job_id = ?'
    cursor.execute(query, (job_id,))
    result = cursor.fetchone()
    conn.close()
    return result is not None

def log_application(job_id: str, company_name: str, job_title: str, recipient_email: str):
    """Logs a successful application to the database."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        query = '''
            INSERT INTO applications (job_id, company_name, job_title, recipient_email, applied_at)
            VALUES (%s, %s, %s, %s, %s)
        ''' if DATABASE_URL else '''
            INSERT INTO applications (job_id, company_name, job_title, recipient_email, applied_at)
            VALUES (?, ?, ?, ?, ?)
        '''
        cursor.execute(query, (job_id, company_name, job_title, recipient_email, datetime.now()))
        conn.commit()
    except Exception as e:
        print(f"Warning: Failed to log application for {job_id}. Reason: {e}")
    finally:
        conn.close()

def db_register_user(email: str, password: str) -> bool:
    """Registers a new user in the DB. Returns True if successful, False if exists."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        query = '''
            INSERT INTO users (email, password)
            VALUES (%s, %s)
        ''' if DATABASE_URL else '''
            INSERT INTO users (email, password)
            VALUES (?, ?)
        '''
        cursor.execute(query, (email, password))
        conn.commit()
        return True
    except Exception:
        return False # Usually means unique constraint (primary key) failed
    finally:
        conn.close()

def db_validate_user(email: str, password: str) -> bool:
    """Validates user credentials against the DB."""
    conn = get_connection()
    cursor = conn.cursor()
    query = 'SELECT password FROM users WHERE email = %s' if DATABASE_URL else 'SELECT password FROM users WHERE email = ?'
    cursor.execute(query, (email,))
    result = cursor.fetchone()
    conn.close()
    
    if result and result[0] == password:
        return True
    return False

# Initialize DB on import
init_db()
