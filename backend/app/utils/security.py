"""Banking System — Security Utilities."""

from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_secret(secret: str) -> str:
    """Hash a secret string (password, pin, cvv)."""
    return pwd_context.hash(secret)

def verify_secret(plain_secret: str, hashed_secret: str) -> bool:
    """Verify a plain secret against a hash."""
    return pwd_context.verify(plain_secret, hashed_secret)
