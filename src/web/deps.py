"""
FastAPI dependencies for Energy Monitor.

Includes authentication and database pool access.
"""

from typing import Annotated, Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from asyncpg import Pool

from src.config import settings
from src.database.connection import get_pool
from src.database.repository import UserRepository
from src.models import User, UserInDB, UserRole
from src.auth import decode_access_token, password_fingerprint

# Token URL must match the login endpoint
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

async def get_user_repo(pool: Annotated[Pool, Depends(get_pool)]) -> UserRepository:
    """Dependency for User repository."""
    return UserRepository(pool)


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    user_repo: Annotated[UserRepository, Depends(get_user_repo)]
) -> User:
    """
    Dependency to get the current authenticated user.
    
    Validates the JWT token and fetches user from DB.
    Raises 401 Unauthorized if invalid.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    token_data = decode_access_token(token)
    if token_data is None or token_data.username is None:
        raise credentials_exception
        
    user = await user_repo.get_user_by_username(token_data.username)
    if user is None or token_data.password_fingerprint != password_fingerprint(user.hashed_password):
        raise credentials_exception
        
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
        
    return User.model_validate(user.model_dump())


async def get_admin_user(
    current_user: Annotated[User, Depends(get_current_user)]
) -> User:
    """
    Dependency to ensure the current user is an administrator.
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Operation not permitted for your role"
        )
    return current_user
