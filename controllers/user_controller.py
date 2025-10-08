from sqlalchemy.orm import Session
from models.user_model import User, Doctor, Patient
from models.user_schema import UserCreate
from sqlalchemy import func
from fastapi import APIRouter, Form, HTTPException, Depends, Request
from sqlalchemy.orm import Session
from models.user_model import User
from models.user_auth_model import UserAuth
from models.user_schema import UserCreate, UserResponse, UserLogin, LoginResponse
from database.db import get_db
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
import bcrypt

router = APIRouter(prefix="/users", tags=["users"])
templates = Jinja2Templates(directory="views/templates")

def create_user(db: Session, user: UserCreate, healthcare_provider_id: int = None, patient_healthcare_provider_id: int = None, specialization: str = "") -> User:

    max_id = db.query(func.max(User.user_id)).scalar() or 0
    new_id = max_id + 1

    db_user = User(
        user_id=new_id,
        first_name=user.first_name,
        last_name=user.last_name,
        date_of_birth=user.date_of_birth,
        address=user.address,
        doctor=user.doctor,
        patient=user.patient,
        email=user.email,
        gender=user.gender,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    if user.doctor:
        if not healthcare_provider_id:
            raise ValueError("Healthcare provider must be provided for doctor")
        new_doctor = Doctor(
            user_id=db_user.user_id,
            healthcare_provider=healthcare_provider_id,
            role=specialization
        )
        db.add(new_doctor)
        db.commit()

    if user.patient:
        new_patient = Patient(
            user_id=db_user.user_id,
            patientnotes=None,
            healthcare_provider_id=patient_healthcare_provider_id
        )
        db.add(new_patient)
        db.commit()

    return db_user

# -------------------- SIGNUP --------------------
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
        UserCreate(**data),
        healthcare_provider_id=data.get("healthcare_provider_id"),
        patient_healthcare_provider_id=data.get("patient_healthcare_provider_id"),
        specialization=data.get("specialization", "")
    )

    # Create user_auth entry
    salt = bcrypt.gensalt()
    password_hash = bcrypt.hashpw(password.encode("utf-8"), salt)
    db_auth = UserAuth(
        user_id=db_user.user_id,
        username=username,
        password_hash=password_hash.decode("utf-8"),
        email=db_user.email,
        password_salt=salt.decode("utf-8")
    )
    db.add(db_auth)
    db.commit()
    db.refresh(db_auth)

    return db_user


# -------------------- LOGIN --------------------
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

    # Save in session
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


# -------------------- LOGOUT --------------------
@router.post("/logout")
def logout(request: Request):
    request.session.clear()
    return {"message": "Logged out successfully"}


# -------------------- GET CURRENT USER --------------------
@router.get("/me")
def get_me(request: Request):
    user = request.session.get("user")
    if not user:
        raise HTTPException(status_code=401, detail="Not logged in")
    return user


# -------------------- PROFILE PAGE --------------------
@router.get("/profile", response_class=HTMLResponse)
def profile(request: Request, db: Session = Depends(get_db)):
    user_session = request.session.get("user")
    if not user_session:
        raise HTTPException(status_code=401, detail="Not logged in")

    user = db.query(User).filter(User.user_id == user_session["user_id"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return templates.TemplateResponse(
        "profile.html",
        {"request": request, "current_user": user}
    )


@router.post("/update-profile")
def update_profile(
    request: Request,
    first_name: str = Form(...),
    last_name: str = Form(None),
    email: str = Form(...),
    date_of_birth: str = Form(...),
    gender: str = Form(None),
    address: str = Form(None),
    db: Session = Depends(get_db)
):
    # check user auth - redirect if not logged in
    user_session = request.session.get("user")
    if not user_session:
        return RedirectResponse(url="/signup")

    user = db.query(User).filter(User.user_id == user_session["user_id"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # updating the UserAuth table email
    UserAuth_FK = db.query(UserAuth).filter(UserAuth.user_id == user.user_id).first()

    # updates
    user.first_name = first_name
    user.last_name = last_name
    user.email = email

    user.date_of_birth = date_of_birth
    user.gender = gender
    user.address = address

    db.flush()

    if UserAuth_FK:
        UserAuth_FK.email = email

    db.commit()
    db.refresh(user)
    if UserAuth_FK:
        db.refresh(UserAuth_FK)

    # update session
    role = "doctor" if user.doctor else "patient"
    request.session["user"] = {
        **request.session["user"],   # force cookie refresh
        "username": user_session.get("username"),
        "email": user.email,
        "role": role
    }

    # redirect back to profile
    return RedirectResponse(url="/profile", status_code=303)

@router.post("/update-password")
def update_password(
    request: Request,
    current_password: str = Form(...),
    new_password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db)
):
    # Get logged-in user
    user_session = request.session.get("user")
    if not user_session:
        raise HTTPException(status_code=401)

    db_auth = db.query(UserAuth).filter(UserAuth.user_id == user_session["user_id"]).first()
    if not db_auth:
        raise HTTPException(status_code=401)

    # Verify current password
    if not bcrypt.checkpw(current_password.encode("utf-8"), db_auth.password_hash.encode("utf-8")):
        raise HTTPException(status_code=400)

    # Check new password confirmation
    if new_password != confirm_password:
        raise HTTPException(status_code=400)

    # Generate new salt and hash
    new_salt = bcrypt.gensalt()
    new_hash = bcrypt.hashpw(new_password.encode("utf-8"), new_salt)

    # Update DB
    db_auth.password_hash = new_hash.decode("utf-8")
    db_auth.password_salt = new_salt.decode("utf-8")
    db.commit()
    db.refresh(db_auth)

    return JSONResponse({"status": "ok", "message": "Password updated successfully"})
