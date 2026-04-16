from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List
from pydantic import BaseModel
import re

import models, schemas, auth
from database import get_db

router = APIRouter(
    prefix="/api/ai",
    tags=["ai-assistant"]
)

class AIQuery(BaseModel):
    query: str

def parse_query_to_filters(query_text: str):
    """
    A very naïve rule-based "AI" parser for the bonus requirement to parse natural language queries.
    In a real app, you would pass `query_text` to an LLM (like OpenAI/Gemini) to generate SQL or exact search params.
    """
    query_text = query_text.lower()
    filters = {}
    
    # Check for Ticket ID
    ticket_id_match = re.search(r'ticket (\d+)', query_text)
    if ticket_id_match:
        filters['ticket_id'] = int(ticket_id_match.group(1))
        
    # Check for Priorities
    if 'high priority' in query_text:
        filters['priority'] = models.TicketPriorityEnum.high
    elif 'medium priority' in query_text:
        filters['priority'] = models.TicketPriorityEnum.medium
    elif 'low priority' in query_text:
        filters['priority'] = models.TicketPriorityEnum.low
        
    # Check for Status
    if 'open ' in query_text or 'open tickets' in query_text:
        filters['status'] = models.TicketStatusEnum.open
    elif 'in_progress' in query_text or 'in progress' in query_text:
        filters['status'] = models.TicketStatusEnum.in_progress
    elif 'resolved' in query_text:
        filters['status'] = models.TicketStatusEnum.resolved
    elif 'closed' in query_text:
        filters['status'] = models.TicketStatusEnum.closed
        
    # Check for User intent
    if 'summarize' in query_text and ticket_id_match:
        filters['action'] = 'summarize'
        
    return filters

@router.post("/ask")
def ask_ai_assistant(
    query_obj: AIQuery, 
    db: Session = Depends(get_db), 
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Endpoint that processes natural-language queries about tickets.
    Examples:
    - "What is the status of ticket 12?"
    - "Show all high priority open tickets"
    - "Summarize ticket 5"
    """
    filters = parse_query_to_filters(query_obj.query)
    
    if not filters:
        return {"response": "I'm sorry, I couldn't understand your query. Try asking for specific ticket IDs, priorities, or statuses."}
    
    db_query = db.query(models.Ticket)
    
    # Enforce access control: regular users can only query their own tickets
    if current_user.role != models.RoleEnum.admin:
        db_query = db_query.filter(models.Ticket.created_by == current_user.id)
    
    if 'ticket_id' in filters:
        db_query = db_query.filter(models.Ticket.id == filters['ticket_id'])
        ticket = db_query.first()
        if not ticket:
             return {"response": f"Ticket {filters['ticket_id']} not found or you don't have access to it."}
        
        if filters.get('action') == 'summarize':
            return {"response": f"Summary for Ticket {ticket.id} ('{ticket.title}'): Description is '{ticket.description}'. It is currently {ticket.status.value} with {ticket.priority.value} priority."}
            
        return {"response": f"Ticket {ticket.id} '{ticket.title}' is currently {ticket.status.value}.", "data": schemas.TicketOut.model_validate(ticket)}
        
    if 'priority' in filters:
        db_query = db_query.filter(models.Ticket.priority == filters['priority'])
    if 'status' in filters:
         db_query = db_query.filter(models.Ticket.status == filters['status'])
         
    results = db_query.all()
    count = len(results)
    
    response_msg = f"Found {count} tickets matching your criteria."
    return {"response": response_msg, "data": [schemas.TicketOut.model_validate(t) for t in results]}
