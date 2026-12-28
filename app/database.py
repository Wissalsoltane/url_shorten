import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Read the database URL from the environment so the app can be configured
# without changing code. Defaults to a local SQLite file.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./url_shortener.db")

# SQLite needs this argument when used with FastAPI because the same connection
# object may be accessed from different threads during requests.
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args)

# Each request will get its own database session from this factory.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for SQLAlchemy ORM models.
Base = declarative_base()


def get_db():
    """Provide a database session for a single request.

    FastAPI's dependency system calls this function, yields the session to the
    route, and then closes it in the finally block even if an error occurs.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create database tables if they do not already exist."""
    # Import models here so SQLAlchemy knows about them before creating tables.
    from app.models import URL  # noqa: F401

    Base.metadata.create_all(bind=engine)
