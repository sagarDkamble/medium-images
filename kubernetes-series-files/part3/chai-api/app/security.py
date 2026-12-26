from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash
from sqlmodel import Session, select

from app.config import settings
from app.database import get_session
from app.models import User

password_hash = PasswordHash.recommended()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/token")
ALGORITHM = "HS256"


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def check_password(password: str, hashed: str) -> bool:
    return password_hash.verify(password, hashed)


def create_token(username: str) -> str:
    expires = datetime.now(timezone.utc) + timedelta(
        minutes=settings.token_minutes)
    data = {"sub": username, "exp": expires}
    return jwt.encode(data, settings.secret_key,
                      algorithm=ALGORITHM)


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    session: Annotated[Session, Depends(get_session)],
) -> User:
    error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"})
    try:
        data = jwt.decode(token, settings.secret_key,
                          algorithms=[ALGORITHM])
    except jwt.InvalidTokenError:
        raise error
    query = select(User).where(User.username == data["sub"])
    user = session.exec(query).first()
    if user is None:
        raise error
    return user
