"""SQLAlchemy models for MediFlix."""
from datetime import datetime
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from backend.database import Base


class User(Base):
    """User account for auth and user-specific data."""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)


class Medication(Base):
    """Stored medication (source of truth for CRUD)."""
    __tablename__ = "medications"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    key: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    what_it_is: Mapped[str] = mapped_column(String(1024), nullable=False)
    what_people_use_it_for: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    common_side_effects: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    important_notes: Mapped[list] = mapped_column(JSON, nullable=False, default=list)


class MedicationSearch(Base):
    """One row per medication search (history). User-specific when user_id is set."""
    __tablename__ = "medication_searches"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("users.id"), nullable=True)
    medication_name: Mapped[str] = mapped_column(String(255), nullable=False)
    searched_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    found: Mapped[bool] = mapped_column(Boolean, nullable=False)
