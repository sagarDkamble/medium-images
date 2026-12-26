from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select

from app.database import get_session
from app.models import MenuItem, MenuItemCreate, User
from app.security import get_current_user

router = APIRouter(prefix="/menu", tags=["Menu"])
SessionDep = Annotated[Session, Depends(get_session)]
StaffDep = Annotated[User, Depends(get_current_user)]


def pagination(skip: Annotated[int, Query(ge=0)] = 0,
               limit: Annotated[int, Query(le=50)] = 10):
    return {"skip": skip, "limit": limit}


@router.get("", response_model=list[MenuItem])
def list_menu(session: SessionDep,
              page: Annotated[dict, Depends(pagination)]):
    query = select(MenuItem).offset(page["skip"])
    return session.exec(query.limit(page["limit"])).all()


@router.get("/{item_id}", response_model=MenuItem)
def get_item(item_id: int, session: SessionDep):
    item = session.get(MenuItem, item_id)
    if item is None:
        raise HTTPException(status_code=404,
                            detail="Item not found")
    return item


@router.post("", response_model=MenuItem,
             status_code=201)
def add_item(item: MenuItemCreate, session: SessionDep,
             staff: StaffDep):
    db_item = MenuItem.model_validate(item)
    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return db_item
