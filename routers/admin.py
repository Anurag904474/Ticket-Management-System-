from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional

import models, schemas, auth
from database import get_db

router = APIRouter(
    prefix="/api/admin",
    tags=["admin"],
    dependencies=[Depends(auth.get_current_admin)]
)

@router.get("/tickets", response_model=List[schemas.TicketOut])
def get_all_tickets(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    status: Optional[models.TicketStatusEnum] = None,
    priority: Optional[models.TicketPriorityEnum] = None,
    db: Session = Depends(get_db)
):
    query = db.query(models.Ticket)
    
    if status is not None:
        query = query.filter(models.Ticket.status == status)
    if priority is not None:
        query = query.filter(models.Ticket.priority == priority)
        
    tickets = query.offset(skip).limit(limit).all()
    return tickets

@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    total_tickets = db.query(models.Ticket).count()
    status_counts = db.query(models.Ticket.status, func.count(models.Ticket.id)).group_by(models.Ticket.status).all()
    priority_counts = db.query(models.Ticket.priority, func.count(models.Ticket.id)).group_by(models.Ticket.priority).all()
    total_users = db.query(models.User).filter(models.User.role == models.RoleEnum.user).count()
    
    return {
        "total_tickets": total_tickets,
        "total_users": total_users,
        "tickets_by_status": {status.value: count for status, count in status_counts},
        "tickets_by_priority": {priority.value: count for priority, count in priority_counts}
    }

@router.delete("/tickets/{ticket_id}", status_code=204)
def delete_any_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(models.Ticket).filter(models.Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    db.delete(ticket)
    db.commit()
    return None
