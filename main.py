from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import models
from database import engine

# Import routers
from routers import users, tickets, admin, ai

# Create the database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Ticket Management System API",
    description="A simple API for managing tickets, complete with User/Admin roles and a naive AI Chatbot interface.",
    version="1.0.0"
)

# Set up CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(users.router)
app.include_router(tickets.router)
app.include_router(admin.router)
app.include_router(ai.router)

@app.get("/")
def root():
    return {"message": "Welcome to the Ticket Management System API. Visit /docs for the interactive API documentation."}
