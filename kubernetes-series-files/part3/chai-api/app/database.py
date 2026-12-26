from sqlmodel import Session, SQLModel, create_engine

from app.config import settings

# SQLite needs one extra setting; PostgreSQL needs none
args = {}
if settings.database_url.startswith("sqlite"):
    args = {"check_same_thread": False}

engine = create_engine(settings.database_url,
                       connect_args=args)


def create_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session
