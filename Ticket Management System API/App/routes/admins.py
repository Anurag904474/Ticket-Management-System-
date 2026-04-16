from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models import Ticket, User
from app.schemas import AdminStats
from app.auth import get_current_user

router = APIRouter()

def check_admin(user: User):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")

@router.get("/stats", response_model=AdminStats)
def get_ticket_stats(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    # Verify Admin Role
    check_admin(current_user)
    
    total = db.query(Ticket).count()
    
    # Efficient grouping using SQLAlchemy func.count
    status_counts = db.query(Ticket.status, func.count(Ticket.id)).group_by(Ticket.status).all()
    priority_counts = db.query(Ticket.priority, func.count(Ticket.id)).group_by(Ticket.priority).all()
    
    return {
        "total_tickets": total,
        "tickets_by_status": dict(status_counts),
        "tickets_by_priority": dict(priority_counts)
    }

@router.get("/users", tags=["Admin Operations"])
def list_all_users(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    check_admin(current_user)
    return db.query(User).all()