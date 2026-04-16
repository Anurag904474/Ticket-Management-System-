from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models import Ticket, User
from app.schemas import TicketCreate, TicketResponse, TicketUpdate, TicketStatusUpdate
from app.auth import get_current_user

router = APIRouter()

@router.post("/", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
def create_ticket(ticket_in: TicketCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    new_ticket = Ticket(
        **ticket_in.dict(),
        created_by=current_user.id
    )
    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)
    return new_ticket

@router.get("/", response_model=List[TicketResponse])
def list_tickets(
    skip: int = 0, 
    limit: int = 10,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    search: Optional[str] = Query(None, description="Search in title or description"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Base query: Users see only theirs, Admins see all
    query = db.query(Ticket)
    if current_user.role != "admin":
        query = query.filter(Ticket.created_by == current_user.id)
    
    # Filters
    if status:
        query = query.filter(Ticket.status == status)
    if priority:
        query = query.filter(Ticket.priority == priority)
    if search:
        query = query.filter(
            (Ticket.title.contains(search)) | (Ticket.description.contains(search))
        )
    
    return query.offset(skip).limit(limit).all()

@router.get("/{ticket_id}", response_model=TicketResponse)
def get_ticket(ticket_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    # Security check: Non-admins can't peek at others' tickets
    if current_user.role != "admin" and ticket.created_by != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this ticket")
    
    return ticket

@router.patch("/{ticket_id}", response_model=TicketResponse)
def update_ticket(ticket_id: int, ticket_up: TicketUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    if current_user.role != "admin" and ticket.created_by != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    update_data = ticket_up.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(ticket, key, value)
    
    db.commit()
    db.refresh(ticket)
    return ticket

@router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ticket(ticket_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    if current_user.role != "admin" and ticket.created_by != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
        
    db.delete(ticket)
    db.commit()
    return None