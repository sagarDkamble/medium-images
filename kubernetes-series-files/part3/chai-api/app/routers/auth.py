from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select

from app.database import get_session
from app.models import User
from app.security import check_password, create_token

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/token")
def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    session: Annotated[Session, Depends(get_session)],
):
    name = form.username
    query = select(User).where(User.username == name)
    user = session.exec(query).first()
    if not user or not check_password(form.password,
                                      user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Wrong username or password")
    return {"access_token": create_token(user.username),
            "token_type": "bearer"}
