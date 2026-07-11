"""
Password hashing and simple form-validation helpers.
"""

import re
from app.extensions import bcrypt


def hash_password(plain_password: str) -> str:
    """Return a bcrypt hash of the given plaintext password."""
    return bcrypt.generate_password_hash(plain_password).decode("utf-8")


def verify_password(hashed_password: str, plain_password: str) -> bool:
    """Check a plaintext password against a stored bcrypt hash."""
    return bcrypt.check_password_hash(hashed_password, plain_password)


def is_valid_email(email: str) -> bool:
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email or ""))


def is_strong_password(password: str) -> bool:
    """
    Require at least 8 characters, one letter, and one number.
    Kept intentionally simple for a final-year academic project.
    """
    if not password or len(password) < 8:
        return False
    has_letter = re.search(r"[A-Za-z]", password)
    has_digit = re.search(r"\d", password)
    return bool(has_letter and has_digit)


def is_valid_roll_number(roll_number: str) -> bool:
    return bool(re.match(r"^[A-Za-z0-9]{4,20}$", roll_number or ""))
