import os
from sqlalchemy import Column, Integer, String, Boolean, Date, ForeignKey, Text
from sqlalchemy.orm import relationship, Session
from database.db import Base, SessionLocal

SCHEMA = os.getenv("DB_SCHEMA")  # schema from .env


# -------------------- Healthcare Provider --------------------
class HealthcareProvider(Base):
    __tablename__ = "healthcare_provider"
    __table_args__ = {"schema": SCHEMA}

    healthcare_id = Column(Integer, primary_key=True, autoincrement=True)
    healthcare_name = Column(String(50), nullable=False)
    healthcare_address = Column(String(100), nullable=False)
    healthcare_phone = Column(String(20), nullable=False)

    # Relationships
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
    gender = Column(String(2), nullable=False)

    # Relationships
    doctor_profile = relationship("Doctor", back_populates="user", uselist=False)
    patient_profile = relationship("Patient", back_populates="user", uselist=False, cascade="all, delete-orphan")
    auth = relationship(
        "UserAuth",
        back_populates="user",
        cascade="all, delete-orphan"
    )

# -------------------- Doctor --------------------
class Doctor(Base):
    __tablename__ = "doctors"
    __table_args__ = {"schema": SCHEMA}

    user_id = Column(Integer, ForeignKey(f"{SCHEMA}.users.user_id"), primary_key=True)
    healthcare_provider = Column(Integer, ForeignKey(f"{SCHEMA}.healthcare_provider.healthcare_id"), nullable=False)  # <-- keep the typo
    role = Column(String(50))

    user = relationship("User", back_populates="doctor_profile")
    provider = relationship("HealthcareProvider", back_populates="doctors", foreign_keys=[healthcare_provider])
# -------------------- Patient --------------------
class Patient(Base):
    __tablename__ = "patient"
    __table_args__ = {"schema": SCHEMA}

    user_id = Column(Integer, ForeignKey(f"{SCHEMA}.users.user_id", ondelete="CASCADE"), primary_key=True)
    patientnotes = Column(Text, nullable=True)  # our postgres db has column name patientNotes,
    healthcare_provider_id = Column("healthcare_provider", Integer, ForeignKey(f"{SCHEMA}.healthcare_provider.healthcare_id"), nullable=True)

    # Relationships
    user = relationship("User", back_populates="patient_profile")
    healthcare = relationship("HealthcareProvider", back_populates="patients")


# -------------------- Helper Functions --------------------
def get_user_by_id(user_id: int):
    """Fetch a user by ID"""
    db: Session = SessionLocal()
    try:
        return db.query(User).filter(User.user_id == user_id).first()
    finally:
        db.close()
