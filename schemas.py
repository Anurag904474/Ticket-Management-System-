from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from models import RoleEnum, TicketStatusEnum, TicketPriorityEnum

# User Schemas
class UserBase(BaseModel):
    username: str
    email: EmailStr

class UserCreate(UserBase):
    password: str
    role: RoleEnum = RoleEnum.user

class UserOut(UserBase):
    id: int
    role: RoleEnum
    is_active: bool

    class Config:
        from_attributes = True

# Token Schemas
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: str | None = None

# Ticket Schemas
class TicketBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=100)
    description: str
    priority: TicketPriorityEnum = TicketPriorityEnum.medium
    category: Optional[str] = None

class TicketCreate(TicketBase):
    pass

class TicketUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    priority: Optional[TicketPriorityEnum] = None
    category: Optional[str] = None
    assigned_to: Optional[int] = None

class TicketStatusUpdate(BaseModel):
    status: TicketStatusEnum

class TicketOut(TicketBase):
    id: int
    status: TicketStatusEnum
    created_by: int
    assigned_to: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
