import os
from sqlalchemy import Column, Integer, String, Boolean, Date, ForeignKey, Text
from sqlalchemy.orm import relationship
from database.db import Base

SCHEMA = os.getenv("DB_SCHEMA")  # use schema from .env

# -------------------- Healthcare Provider --------------------
class HealthcareProvider(Base):
    __tablename__ = "healthcare_provider"
    __table_args__ = {"schema": SCHEMA}

    healthcare_id = Column(Integer, primary_key=True, autoincrement=True)
    healthcare_name = Column(String(50), nullable=False)
    healthcare_address = Column(String(100), nullable=False)
    healthcare_phone = Column(String(20), nullable=False)

    # Relationship to Doctor
    doctors = relationship("Doctor", back_populates="provider")
    patients = relationship("Patient", back_populates="healthcare")




# -------------------- User --------------------
class User(Base):
    __tablename__ = "users"
    __table_args__ = {"schema": SCHEMA}

    user_id = Column(Integer, primary_key=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50))
    date_of_birth = Column(Date, nullable=False)
    address = Column(String(255))
    doctor = Column(Boolean, default=False)
    patient = Column(Boolean, default=False)
    email = Column(String(255), nullable=False, unique=True)
    gender = Column(String(2))

    patient_profile = relationship("Patient", back_populates="user", uselist=False)
    doctor_profile = relationship("Doctor", back_populates="user", uselist=False)



# -------------------- Doctor --------------------
class Doctor(Base):
    __tablename__ = "doctors"
    __table_args__ = {"schema": SCHEMA}

    user_id = Column(Integer, ForeignKey(f"{SCHEMA}.users.user_id"), primary_key=True)
    # Note the typo matches the actual DB column
    heathcare_provider = Column(Integer, ForeignKey(f"{SCHEMA}.healthcare_provider.healthcare_id"), nullable=False)
    role = Column(String(50))

    provider = relationship("HealthcareProvider", back_populates="doctors")
    user = relationship("User", back_populates="doctor_profile")



# -------------------- Patient --------------------
class Patient(Base):
    __tablename__ = "patient"
    __table_args__ = {"schema": SCHEMA}

    user_id = Column(Integer, ForeignKey(f"{SCHEMA}.users.user_id"), primary_key=True)
    patientnotes = Column(Text, nullable=True)
    healthcare_provider = Column(Integer, ForeignKey(f"{SCHEMA}.healthcare_provider.healthcare_id"), nullable=True)

    # Relationships
    user = relationship("User", back_populates="patient_profile")
    healthcare = relationship("HealthcareProvider", back_populates="patients")
