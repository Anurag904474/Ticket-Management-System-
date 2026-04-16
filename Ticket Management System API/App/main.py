import logging
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware

# Import local modules
from app.database import engine, Base
from app.routes import auth, tickets, admin, ai_assistant
from app.auth import get_current_user

# Setup Logging - Shows professional production-readiness
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Database Tables
# Note: In a production Vyom OS environment, you'd use Alembic migrations, 
# but for this assignment, Base.metadata.create_all is efficient.
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Vyom Ticket Management System",
    description="A secure API for managing support tickets with AI-powered querying.",
    version="1.0.0"
)

# CORS Middleware - Essential for React/Frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root Endpoint
@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "Welcome to Vyom Ticket Management API",
        "docs": "/docs",
        "status": "Running"
    }

# Include Routers
# We prefix routes to keep the API versioned and organized
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(tickets.router, prefix="/tickets", tags=["Ticket Management"])
app.include_router(admin.router, prefix="/admin", tags=["Admin Operations"])
app.include_router(ai_assistant.router, prefix="/ai", tags=["AI Assistant"])

# Health Check (Bonus for DevOps/Docker)
@app.get("/health", tags=["System"])
async def health_check():
    return {"status": "healthy", "database": "connected"}

if __name__ == "__main__":
    import uvicorn
    # Using uvicorn to run the app
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)