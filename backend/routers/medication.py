from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Medication, MedicationSearch, User
from backend.routers.auth import get_current_user, get_current_user_optional
from backend.schemas import MedicationCreate, MedicationResponse, MedicationUpdate
from backend.services import get_medication_info

router = APIRouter()


def _key_from_name(name: str) -> str:
    return name.lower().strip().replace(" ", "-").replace("'", "")


@router.get("/medications", response_model=dict)
def list_medications(db: Session = Depends(get_db)):
    """List all medications (key + name). Use GET /medication?medication_name=<key> to get details."""
    stmt = select(Medication).order_by(Medication.key)
    rows = db.execute(stmt).scalars().all()
    return {
        "medications": [{"id": r.id, "key": r.key, "name": r.name} for r in rows]
    }


@router.get("/medications/{medication_id}", response_model=MedicationResponse)
def get_medication_by_id(medication_id: int, db: Session = Depends(get_db)):
    """Get one medication by ID (CRUD read)."""
    stmt = select(Medication).where(Medication.id == medication_id)
    med = db.execute(stmt).scalars().one_or_none()
    if not med:
        raise HTTPException(status_code=404, detail="Medication not found")
    return med


@router.post("/medications", response_model=MedicationResponse, status_code=201)
def create_medication(payload: MedicationCreate, db: Session = Depends(get_db)):
    """Create a new medication (CRUD create). Key is derived from name."""
    key = _key_from_name(payload.name)
    existing = db.execute(select(Medication).where(Medication.key == key)).scalars().one_or_none()
    if existing:
        raise HTTPException(status_code=400, detail=f"Medication with key '{key}' already exists")
    med = Medication(
        key=key,
        name=payload.name,
        what_it_is=payload.what_it_is,
        what_people_use_it_for=payload.what_people_use_it_for,
        common_side_effects=payload.common_side_effects,
        important_notes=payload.important_notes,
    )
    db.add(med)
    db.commit()
    db.refresh(med)
    return med


@router.put("/medications/{medication_id}", response_model=MedicationResponse)
def update_medication(medication_id: int, payload: MedicationUpdate, db: Session = Depends(get_db)):
    """Update a medication by ID (CRUD update)."""
    stmt = select(Medication).where(Medication.id == medication_id)
    med = db.execute(stmt).scalars().one_or_none()
    if not med:
        raise HTTPException(status_code=404, detail="Medication not found")
    if payload.name is not None:
        med.name = payload.name
    if payload.what_it_is is not None:
        med.what_it_is = payload.what_it_is
    if payload.what_people_use_it_for is not None:
        med.what_people_use_it_for = payload.what_people_use_it_for
    if payload.common_side_effects is not None:
        med.common_side_effects = payload.common_side_effects
    if payload.important_notes is not None:
        med.important_notes = payload.important_notes
    db.commit()
    db.refresh(med)
    return med


@router.delete("/medications/{medication_id}", status_code=204)
def delete_medication(medication_id: int, db: Session = Depends(get_db)):
    """Delete a medication by ID (CRUD delete)."""
    stmt = select(Medication).where(Medication.id == medication_id)
    med = db.execute(stmt).scalars().one_or_none()
    if not med:
        raise HTTPException(status_code=404, detail="Medication not found")
    db.delete(med)
    db.commit()
    return None


@router.get("/medication")
def medication_endpoint(
    medication_name: str = Query(
        ...,
        min_length=2,
        description="Exact medication name (e.g. acetaminophen, metformin). Use GET /medications for the full list. Case-insensitive.",
        examples=["acetaminophen"],
    ),
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_current_user_optional),
):
    """Search medication by name (key). If logged in, search is saved to your history."""
    result = get_medication_info(medication_name, db)
    found = result.get("confidence") == "High"
    search = MedicationSearch(
        medication_name=medication_name.strip(),
        found=found,
        user_id=current_user.id if current_user else None,
    )
    db.add(search)
    db.commit()
    return result


@router.get("/history")
def get_history(
    limit: int = Query(50, ge=1, le=200, description="Max number of recent searches to return"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return your medication search history (protected: requires login)."""
    stmt = (
        select(MedicationSearch)
        .where(MedicationSearch.user_id == current_user.id)
        .order_by(desc(MedicationSearch.searched_at))
        .limit(limit)
    )
    rows = db.execute(stmt).scalars().all()
    return {
        "history": [
            {
                "id": r.id,
                "medication_name": r.medication_name,
                "searched_at": r.searched_at.isoformat() if r.searched_at else None,
                "found": r.found,
            }
            for r in rows
        ]
    }


@router.get("/health")
def health_endpoint():
    return {"status": "running"}