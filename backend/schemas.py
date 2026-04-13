"""Pydantic schemas for API request/response."""
from pydantic import BaseModel, EmailStr, Field


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: int
    email: str

    class Config:
        from_attributes = True


class MedicationBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    what_it_is: str = Field(..., min_length=1, max_length=1024)
    what_people_use_it_for: list[str] = Field(default_factory=list)
    common_side_effects: list[str] = Field(default_factory=list)
    important_notes: list[str] = Field(default_factory=list)


class MedicationCreate(MedicationBase):
    """Payload for creating a medication. Key is derived from name (lowercase, no spaces)."""
    pass


class MedicationUpdate(BaseModel):
    """Payload for updating a medication (all optional)."""
    name: str | None = Field(None, min_length=1, max_length=255)
    what_it_is: str | None = Field(None, min_length=1, max_length=1024)
    what_people_use_it_for: list[str] | None = None
    common_side_effects: list[str] | None = None
    important_notes: list[str] | None = None


class MedicationResponse(MedicationBase):
    id: int
    key: str

    class Config:
        from_attributes = True
