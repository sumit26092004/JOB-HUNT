import os
from database import db_register_user, db_validate_user

def register_user(email: str, password: str) -> bool:
    """Registers a new user via the database backend."""
    return db_register_user(email, password)

def validate_user(email: str, password: str) -> bool:
    """Validates user credentials via the database backend."""
    return db_validate_user(email, password)
