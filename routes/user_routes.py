from fastapi import APIRouter, HTTPException, Depends, Request
from sqlalchemy.orm import Session
from models.user_model import User
from models.user_schema import UserCreate, UserResponse
from database.db import get_db
from controllers.user_controller import create_user

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/signup", response_model=UserResponse)
async def signup(request: Request, db: Session = Depends(get_db)):
    # Get raw JSON data
    data = await request.json()

    # Convert role to booleans
    role = data.get("role", "").lower()
    if role not in ("doctor", "patient"):
        raise HTTPException(status_code=400, detail="Invalid role selected")
    data["doctor"] = role == "doctor"
    data["patient"] = role == "patient"

    # Remove role before creating UserCreate
    data.pop("role", None)

    # Create Pydantic object
    user = UserCreate(**data)

    # Check email uniqueness
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    return create_user(db, user)
