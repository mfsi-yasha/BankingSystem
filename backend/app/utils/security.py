"""Banking System — Security Utilities."""

from pwdlib import PasswordHash
from pwdlib.hashers.bcrypt import BcryptHasher
import jwt
from datetime import datetime, timedelta
from typing import Optional

password_hash = PasswordHash((BcryptHasher(),))

def hash_secret(secret: str) -> str:
    """Hash a secret string (password, pin, cvv)."""
    return password_hash.hash(secret)

def verify_secret(plain_secret: str, hashed_secret: str) -> bool:
    """Verify a plain secret against a hash."""
    return password_hash.verify(plain_secret, hashed_secret)

def create_access_token(data: dict, secret_key: str, expires_delta: Optional[timedelta] = None) -> str:
    """Create a standard JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, secret_key, algorithm="HS256")
    return encoded_jwt

def verify_token(token: str, secret_key: str) -> dict:
    """Decode and verify a JWT token. Raises PyJWTError on failure."""
    return jwt.decode(token, secret_key, algorithms=["HS256"])
