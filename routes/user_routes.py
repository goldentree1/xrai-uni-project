from fastapi import APIRouter, HTTPException, Depends, Request
from sqlalchemy.orm import Session
from models.user_model import User, Doctor
from models.user_auth_model import UserAuth
from models.user_schema import UserCreate, UserResponse, UserLogin, LoginResponse
from database.db import get_db
from controllers.user_controller import create_user
import bcrypt

router = APIRouter(prefix="/users", tags=["users"])

# User sign up 
@router.post("/signup", response_model=UserResponse)
async def signup(request: Request, db: Session = Depends(get_db)):
    data = await request.json()

    # Convert role to booleans
    role = data.get("role", "").lower()
    if role not in ("doctor", "patient"):
        raise HTTPException(status_code=400, detail="Invalid role selected")
    data["doctor"] = role == "doctor"
    data["patient"] = role == "patient"

    # Extract auth fields
    username = data.get("username")
    password = data.get("password")
    if not username or not password:
        raise HTTPException(status_code=400, detail="Username and password are required")

    # Check email uniqueness
    if db.query(User).filter(User.email == data["email"]).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    # Check username uniqueness
    if db.query(UserAuth).filter(UserAuth.username == username).first():
        raise HTTPException(status_code=400, detail="Username already taken")

    # Remove fields not in UserCreate
    data.pop("role", None)
    data.pop("username", None)
    data.pop("password", None)

    # Create user profile
    db_user = create_user(
        db,
        UserCreate(**data),  # create the Pydantic model
        healthcare_provider_id=data.get("healthcare_provider_id"),  # optional int
        patient_healthcare_provider_id=data.get("patient_healthcare_provider_id"),
        specialization=data.get("specialization", "")
    )


    # if role == "doctor":
    #     healthcare_provider_id = data.get("healthcare_provider_id")
    #     if not healthcare_provider_id:
    #         raise HTTPException(status_code=400, detail="Healthcare provider required for doctor")

    #     doctor_entry = Doctor(
    #         user_id=db_user.user_id,
    #         heathcare_provider=healthcare_provider_id,  # matches model
    #         role="Doctor"
    #     )
    #     db.add(doctor_entry)
    #     db.commit()
    #     db.refresh(doctor_entry)


    # Create user_auth entry
    salt = bcrypt.gensalt()
    password_hash = bcrypt.hashpw(password.encode("utf-8"), salt)
    db_auth = UserAuth(
        user_id=db_user.user_id,
        username=username,
        password_hash=password_hash.decode("utf-8"),
        email = db_user.email, 
        password_salt = salt.decode("utf-8")

    )
    db.add(db_auth)
    db.commit()
    db.refresh(db_auth)

    return db_user

# User login
@router.post("/login", response_model=LoginResponse)
def login(credentials: UserLogin, request: Request, db: Session = Depends(get_db)):
    # Look up auth record
    db_auth = db.query(UserAuth).filter(UserAuth.username == credentials.username).first()
    if not db_auth:
        raise HTTPException(status_code=400, detail="Invalid username or password")

    # Verify password
    if not bcrypt.checkpw(credentials.password.encode("utf-8"), db_auth.password_hash.encode("utf-8")):
        raise HTTPException(status_code=400, detail="Invalid username or password")

    # Fetch user profile
    user = db.query(User).filter(User.user_id == db_auth.user_id).first()
    role = "doctor" if user.doctor else "patient" if user.patient else "unknown"

    # ✅ Save in session
    request.session["user"] = {
        "user_id": user.user_id,
        "username": db_auth.username,
        "email": user.email,
        "role": role
    }

    return LoginResponse(
        user_id=user.user_id,
        username=db_auth.username,
        email=user.email,
        role=role
    )

# logs out user
@router.post("/logout")
def logout(request: Request):
    request.session.clear()
    return {"message": "Logged out successfully"}

# gets session 
@router.get("/me")
def get_me(request: Request):
    user = request.session.get("user")
    if not user:
        raise HTTPException(status_code=401, detail="Not logged in")
    return user