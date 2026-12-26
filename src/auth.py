"""
Authentication and security utilities for Energy Monitor.

Handles password hashing, JWT token generation, and verification.
"""

import hashlib
import hmac
from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
from passlib.context import CryptContext

from src.config import settings
from src.models import TokenData, UserRole

# Password hashing context
# Using bcrypt for local secure hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain text password against a hash."""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Generate a hash from a plain text password."""
    return pwd_context.hash(password)


def password_fingerprint(hashed_password: str) -> str:
    """Ties a token to the password it was issued for, so changing the password revokes it."""
    key = settings.auth.secret_key.encode()
    return hmac.new(key, hashed_password.encode(), hashlib.sha256).hexdigest()[:32]


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT access token.
    
    Args:
        data: Dictionary of data to encode in the token (claims)
        expires_delta: Optional custom expiration time
        
    Returns:
        Encoded JWT string
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.auth.access_token_expire_minutes)
    
    to_encode.update({"exp": expire})
    
    encoded_jwt = jwt.encode(
        to_encode, 
        settings.auth.secret_key, 
        algorithm=settings.auth.algorithm
    )
    
    return encoded_jwt


def decode_access_token(token: str) -> Optional[TokenData]:
    """
    Decode and validate a JWT access token.
    
    Args:
        token: JWT token string
        
    Returns:
        TokenData if valid, None otherwise
    """
    try:
        payload = jwt.decode(
            token, 
            settings.auth.secret_key, 
            algorithms=[settings.auth.algorithm]
        )
        username: str = payload.get("sub")
        role_str: str = payload.get("role")
        
        if username is None:
            return None

        try:
            role = UserRole(role_str) if role_str else None
        except ValueError:
            return None

        return TokenData(username=username, role=role, password_fingerprint=payload.get("pwd"))
    except jwt.PyJWTError:
        return None
