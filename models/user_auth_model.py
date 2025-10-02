from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.sql import func
from database.db import Base
from sqlalchemy.orm import relationship
import os

class UserAuth(Base):
    __tablename__ = "user_auth"
    __table_args__ = {"schema": os.getenv("DB_SCHEMA")}

    auth_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey(f"{os.getenv('DB_SCHEMA')}.users.user_id"), nullable=False)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(Text, nullable=False)
    password_salt = Column(Text, nullable=False)
    created = Column(DateTime(timezone=True), server_default=func.now())
    last_login = Column(DateTime(timezone=True))
    failed_logins = Column(Integer, default=0)
    user = relationship("User", back_populates="auth")

    
