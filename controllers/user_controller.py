from sqlalchemy.orm import Session
from models.user_model import User, Doctor, Patient
from models.user_schema import UserCreate, UserSignup
from sqlalchemy import func

import bcrypt
from models.user_auth_model import UserAuth

def create_user(db: Session, user: UserCreate, healthcare_provider_id: int = None, patient_healthcare_provider_id: int = None, specialization: str = "") -> User:

    max_id = db.query(func.max(User.user_id)).scalar() or 0
    new_id = max_id + 1

    db_user = User(
        user_id = new_id,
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
            heathcare_provider=healthcare_provider_id,
            role=specialization
        )
        db.add(new_doctor)
        db.commit()

    if user.patient:
        new_patient = Patient(
            user_id=db_user.user_id,
            patientnotes=None,  # could extend schema to accept notes
            healthcare_provider=patient_healthcare_provider_id
        )
        db.add(new_patient)
        db.commit()

    return db_user

    # return db_user

# def create_user(db: Session, user: UserSignup):
#     # 1. Create User entry

#     max_id = db.query(func.max(User.user_id)).scalar() or 0
#     new_id = max_id + 1

#     db_user = User(
#         user_id = new_id,
#         first_name=user.first_name,
#         last_name=user.last_name,
#         date_of_birth=user.date_of_birth,
#         address=user.address,
#         email=user.email,
#         doctor=user.doctor,
#         patient=user.patient,
#         gender=user.gender
#     )
#     db.add(db_user)
#     db.flush()  # ensures db_user.user_id is available

#     # 2. Hash password
#     salt = bcrypt.gensalt()
#     password_hash = bcrypt.hashpw(user.password.encode("utf-8"), salt)

#     # 3. Create UserAuth entry
#     db_auth = UserAuth(
#         user_id=db_user.user_id,
#         username=user.username,
#         email=user.email,
#         password_hash=password_hash.decode("utf-8"),
#         password_salt=salt.decode("utf-8"),
#     )
#     db.add(db_auth)

#     db.commit()
#     db.refresh(db_user)
#     return db_user
