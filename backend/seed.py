"""Seed database from in-memory data if empty."""
from sqlalchemy import func, select
from backend.data import MEDICATIONS
from backend.database import SessionLocal
from backend.models import Medication


def seed_medications_if_empty() -> None:
    """Insert medications from data.MEDICATIONS if the medications table is empty."""
    db = SessionLocal()
    try:
        count = db.execute(select(func.count()).select_from(Medication)).scalar() or 0
        if count > 0:
            return
        for key, data in MEDICATIONS.items():
            m = Medication(
                key=key,
                name=data["name"],
                what_it_is=data["what_it_is"],
                what_people_use_it_for=data.get("what_people_use_it_for", []),
                common_side_effects=data.get("common_side_effects", []),
                important_notes=data.get("important_notes", []),
            )
            db.add(m)
        db.commit()
    finally:
        db.close()
