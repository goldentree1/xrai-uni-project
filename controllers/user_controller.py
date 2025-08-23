from sqlalchemy.orm import Session
from models.user_model import User
from models.user_schema import UserCreate
from sqlalchemy import func

def create_user(db: Session, user: UserCreate):

    # Get the current maximum user_id
    max_id = db.query(func.max(User.user_id)).scalar() or 0
    new_id = max_id + 1

    db_user = User(
        user_id = new_id,
        first_name=user.first_name,
        last_name=user.last_name,
        date_of_birth=user.date_of_birth,
        address=user.address,
        email=user.email,
        doctor=user.doctor,
        patient=user.patient,
        gender=user.gender
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user
