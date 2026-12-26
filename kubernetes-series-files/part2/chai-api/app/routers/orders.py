from datetime import datetime
from typing import Annotated

from fastapi import (APIRouter, BackgroundTasks, Depends,
                     HTTPException)
from sqlmodel import Session

from app.database import get_session
from app.models import (MenuItem, Order, OrderCreate,
                        StatusUpdate, User)
from app.security import get_current_user

router = APIRouter(prefix="/orders", tags=["Orders"])
SessionDep = Annotated[Session, Depends(get_session)]
StaffDep = Annotated[User, Depends(get_current_user)]


def tell_kitchen(order_id: int, item: str, qty: int):
    """Runs after the response has been sent."""
    now = datetime.now().strftime("%H:%M:%S")
    line = f"{now} order #{order_id}: {qty} x {item}"
    with open("kitchen_log.txt", "a") as f:
        f.write(line + "\n")


@router.post("", response_model=Order, status_code=201)
def place_order(order: OrderCreate, session: SessionDep,
                background: BackgroundTasks):
    item = session.get(MenuItem, order.item_id)
    if item is None:
        raise HTTPException(status_code=404,
                            detail="Item not found")
    total = item.price * order.quantity
    db_order = Order.model_validate(
        order, update={"total": total})
    session.add(db_order)
    session.commit()
    session.refresh(db_order)
    background.add_task(tell_kitchen, db_order.id,
                        item.name, order.quantity)
    return db_order


def find_order(order_id: int, session: SessionDep) -> Order:
    order = session.get(Order, order_id)
    if order is None:
        raise HTTPException(status_code=404,
                            detail="Order not found")
    return order


OrderDep = Annotated[Order, Depends(find_order)]


@router.get("/{order_id}", response_model=Order)
def get_order(order: OrderDep):
    return order


@router.patch("/{order_id}", response_model=Order)
def update_status(update: StatusUpdate, order: OrderDep,
                  session: SessionDep, staff: StaffDep):
    order.status = update.status
    session.add(order)
    session.commit()
    session.refresh(order)
    return order
