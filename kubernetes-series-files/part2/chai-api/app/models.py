from datetime import datetime, timezone
from enum import Enum

from sqlmodel import Field, SQLModel


class MenuItemBase(SQLModel):
    name: str = Field(min_length=2, max_length=40)
    price: int = Field(gt=0, le=1000)
    veg: bool = True


class MenuItem(MenuItemBase, table=True):
    id: int | None = Field(default=None, primary_key=True)


class MenuItemCreate(MenuItemBase):
    pass


class OrderStatus(str, Enum):
    received = "received"
    ready = "ready"
    served = "served"


class OrderCreate(SQLModel):
    customer: str = Field(min_length=2, max_length=30)
    item_id: int
    quantity: int = Field(default=1, ge=1, le=10)


class Order(OrderCreate, table=True):
    id: int | None = Field(default=None, primary_key=True)
    item_id: int = Field(foreign_key="menuitem.id")
    total: int
    status: OrderStatus = OrderStatus.received
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc))


class StatusUpdate(SQLModel):
    status: OrderStatus


class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    username: str = Field(unique=True)
    hashed_password: str
