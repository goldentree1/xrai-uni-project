from sqlalchemy.orm import Session
from models.user_model import User
from models.user_schema import UserCreate

def create_user(db: Session, user: UserCreate):
    db_user = User(
        user_id = user.user_id,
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
