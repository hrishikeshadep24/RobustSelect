"""SQLModel + SQLite database setup."""
from sqlmodel import SQLModel, create_engine, Session
from contextlib import contextmanager
from .config import settings

engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False},
    echo=settings.debug,
)


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


@contextmanager
def get_session():
    with Session(engine) as session:
        yield session


def get_db():
    """FastAPI dependency for DB session."""
    with Session(engine) as session:
        yield session
