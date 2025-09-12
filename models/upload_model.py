from sqlalchemy import Column, Integer, String, Text, Date, Boolean, ForeignKey, LargeBinary
from sqlalchemy.orm import relationship
from database.db import Base
import os

SCHEMA = os.getenv("DB_SCHEMA")

class Upload(Base):
    __tablename__ = "upload"
    __table_args__ = {"schema": SCHEMA}

    upload_id = Column(Integer, primary_key=True)
    upload_name = Column(String(50), nullable=False)
    upload_notes = Column(Text)
    upload_owner = Column(Integer, ForeignKey(f"{SCHEMA}.users.user_id"))
    upload_date = Column(Date)

class UploadAccess(Base):
    __tablename__ = "upload_access"
    __table_args__ = {"schema": SCHEMA}

    upload_id = Column(Integer, ForeignKey(f"{SCHEMA}.upload.upload_id"), primary_key=True)
    user_id = Column(Integer, ForeignKey(f"{SCHEMA}.users.user_id"), primary_key=True)
    permissions = Column(Integer, default=1)

class XrayImage(Base):
    __tablename__ = "xray_image"
    __table_args__ = {"schema": SCHEMA}

    xray_id = Column(Integer, primary_key=True)
    upload_id = Column(Integer, ForeignKey(f"{SCHEMA}.upload.upload_id"))
    notes = Column(Text)
    upload_date = Column(Date)
    prediction = Column(Text)
    bone_name = Column(String(25))
    fracture = Column(Boolean, default=False)
    image_data = Column(LargeBinary, nullable=False)
