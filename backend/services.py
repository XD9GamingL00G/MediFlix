from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.data import DISCLAIMER_TEXT
from backend.models import Medication


def build_response(confidence: str, medication: dict | None = None):
    return {
        "confidence": confidence,
        "name": medication.get("name") if medication else None,
        "what_it_is": medication.get("what_it_is") if medication else None,
        "what_people_use_it_for": medication.get("what_people_use_it_for") if medication else [],
        "common_side_effects": medication.get("common_side_effects") if medication else [],
        "important_notes": medication.get("important_notes") if medication else [],
        "disclaimer": DISCLAIMER_TEXT
    }


def _medication_to_dict(m: Medication) -> dict:
    return {
        "name": m.name,
        "what_it_is": m.what_it_is,
        "what_people_use_it_for": m.what_people_use_it_for or [],
        "common_side_effects": m.common_side_effects or [],
        "important_notes": m.important_notes or [],
    }


def get_medication_info(medication_name: str, db: Session):
    """Look up medication by name (key) in the database. Returns API response dict."""
    if not medication_name or not medication_name.strip():
        return build_response("Low")

    key = medication_name.lower().strip()
    stmt = select(Medication).where(Medication.key == key)
    med = db.execute(stmt).scalars().one_or_none()
    if not med:
        return build_response("Low")
    return build_response("High", _medication_to_dict(med))