from beanie import Document
from pydantic import EmailStr, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class UserRole(str, Enum):
    ADMIN = "admin"
    USER  = "user"


class User(Document):
    full_name:  str
    email:      EmailStr
    password_hash: str
    role:       UserRole           = UserRole.USER
    is_active:  bool               = True
    created_at: datetime           = Field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = None

    class Settings:
        name    = "users"
        indexes = ["email"]