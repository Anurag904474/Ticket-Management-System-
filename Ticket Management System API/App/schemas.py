from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

# --- Enums for Consistency ---
class TicketStatus(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"

class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

# --- User Schemas ---
class UserBase(BaseModel):
    username: str
    email: EmailStr
    role: str = "user" # Default role

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

class UserOut(UserBase):
    id: int
    
    class Config:
        from_attributes = True # Allows Pydantic to read SQLAlchemy models

class Token(BaseModel):
    access_token: str
    token_type: str

# --- Ticket Schemas ---
class TicketBase(BaseModel):
    title: str
    description: str
    priority: Priority = Priority.MEDIUM
    category: str

class TicketCreate(TicketBase):
    pass

class TicketUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TicketStatus] = None
    priority: Optional[Priority] = None
    assigned_to: Optional[int] = None

class TicketStatusUpdate(BaseModel):
    status: TicketStatus

class TicketResponse(TicketBase):
    id: int
    status: TicketStatus
    created_by: int
    assigned_to: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# --- AI & Stats Schemas ---
class AIQueryRequest(BaseModel):
    query: str

class AdminStats(BaseModel):
    total_tickets: int
    tickets_by_status: dict
    tickets_by_priority: dict