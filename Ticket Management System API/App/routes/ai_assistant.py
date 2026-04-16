import re
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Ticket, User
from app.auth import get_current_user
from app.schemas import AIQueryRequest

router = APIRouter()

@router.post("/query")
def ask_ai(request: AIQueryRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = request.query.lower()
    
    # 1. Logic for "Status of ticket X"
    ticket_match = re.search(r"status of ticket (\d+)", query)
    if ticket_match:
        t_id = int(ticket_match.group(1))
        ticket = db.query(Ticket).filter(Ticket.id == t_id).first()
        if ticket:
            return {"answer": f"The status of ticket {t_id} is '{ticket.status}'."}
        return {"answer": "I couldn't find a ticket with that ID."}

    # 2. Logic for "High priority open tickets"
    if "high priority" in query and "open" in query:
        tickets = db.query(Ticket).filter(Ticket.priority == "high", Ticket.status == "open").all()
        titles = [f"#{t.id}: {t.title}" for t in tickets]
        return {"answer": f"Found {len(titles)} high priority open tickets: {', '.join(titles)}"}

    # 3. Logic for "Summarize ticket X"
    sum_match = re.search(r"summarize ticket (\d+)", query)
    if sum_match:
        t_id = int(sum_match.group(1))
        ticket = db.query(Ticket).filter(Ticket.id == t_id).first()
        if ticket:
            # Simple extractive summary (you can replace this with an LLM call)
            summary = f"Ticket {t_id} is a {ticket.priority} priority {ticket.category} issue titled '{ticket.title}'."
            return {"answer": summary}

    return {
        "answer": "I'm not sure how to help with that yet. Try asking 'What is the status of ticket 1' or 'Show high priority open tickets'."
    }