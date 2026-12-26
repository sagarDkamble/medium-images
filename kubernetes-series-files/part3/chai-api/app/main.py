import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select

from app.config import settings
from app.database import create_tables, engine
from app.models import MenuItem, User
from app.routers import auth, menu, orders
from app.security import hash_password

STARTER_MENU = [
    MenuItem(name="Masala Chai", price=20),
    MenuItem(name="Ginger Chai", price=25),
    MenuItem(name="Samosa", price=15),
    MenuItem(name="Chicken Roll", price=90, veg=False),
]


def seed_data():
    with Session(engine) as session:
        if not session.exec(select(MenuItem)).first():
            session.add_all(STARTER_MENU)
        if not session.exec(select(User)).first():
            session.add(User(
                username=settings.admin_username,
                hashed_password=hash_password(
                    settings.admin_password)))
        session.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    seed_data()
    yield


app = FastAPI(title="Chai Corner API", version="2.0",
              lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_timer(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    ms = (time.perf_counter() - start) * 1000
    response.headers["X-Process-Time-ms"] = f"{ms:.1f}"
    return response


app.include_router(auth.router)
app.include_router(menu.router)
app.include_router(orders.router)


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "ok"}
