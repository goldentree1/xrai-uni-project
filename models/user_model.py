import os
from sqlalchemy import Column, Integer, String, Boolean, Date
from database.db import Base, DB_SCHEMA

class User(Base):
    __tablename__ = "users"
    __table_args__ = {"schema": os.getenv("DB_SCHEMA")}  # use the schema from .env

    user_id = Column(Integer, primary_key=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50))
    date_of_birth = Column(Date, nullable=False)
    address = Column(String(255))
    doctor = Column(Boolean, default=False)
    patient = Column(Boolean, default=False)
    email = Column(String(255), nullable=False, unique=True)
    gender = Column(String(2))
