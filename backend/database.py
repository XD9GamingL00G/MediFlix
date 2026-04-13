"""SQLite database setup for MediFlix."""
from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

# SQLite file in project root
_db_path = Path(__file__).resolve().parent.parent / "mediflix.db"
DATABASE_URL = f"sqlite:///{_db_path}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """Dependency that yields a DB session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all tables. Call on app startup."""
    from backend import models  # noqa: F401 - ensure models are registered
    Base.metadata.create_all(bind=engine)
    # Add user_id to medication_searches if upgrading from pre-auth schema
    with engine.connect() as conn:
        try:
            conn.execute(text("ALTER TABLE medication_searches ADD COLUMN user_id INTEGER"))
            conn.commit()
        except Exception:
            conn.rollback()
            # Column already exists or table doesn't exist yet
            pass
