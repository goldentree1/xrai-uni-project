from pydantic import BaseModel, EmailStr
from datetime import date
from typing import Optional

class UserCreate(BaseModel):
    # user_id:int
    first_name: str
    last_name: Optional[str]
    date_of_birth: date
    address: Optional[str]
    doctor: Optional[bool] = False
    patient: Optional[bool] = False
    email: str
    gender: str

class UserSignup(BaseModel):
    first_name: str
    last_name: Optional[str] = None
    date_of_birth: date
    address: Optional[str] = None
    email: str
    gender: str
    doctor: Optional[bool] = False
    patient: Optional[bool] = False
    username: str
    password: str 

class UserResponse(BaseModel):
    # user_id: int
    first_name: str
    last_name: Optional[str]
    date_of_birth: date
    address: Optional[str]
    doctor: bool
    patient: bool
    email: str
    gender: str

    class Config:
        orm_mode = True
