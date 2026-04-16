# Ticket Management System API

This is a Python-based RESTful API for a Ticket Management System, built using FastAPI, SQLAlchemy, and SQLite.  
It features secure JWT authentication, role-based access control (Admin/User), and a naive AI chatbot interface.

## Prerequisites
- Python 3.9+
- Docker (optional, for containerization)

## Installation and Setup (Local)
1. Clone the repository and navigate to the directory.
2. Create a virtual environment:
   `python -m venv venv`
3. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`
4. Install dependencies:
   `pip install -r requirements.txt`
5. Copy `.env.example` to `.env` and set up the variables.
6. Run the application:
   `uvicorn main:app --reload`
7. Visit `http://128.0.0.1:8000/docs` to see the interactive Swagger UI API documentation.

## Running with Docker
1. Ensure Docker Desktop is installed and running.
2. Build and run the containers using Docker Compose:
   `docker-compose up -d --build`
3. Visit `http://localhost:8000/docs` to use the API.

## Features
- **Authentication**: User registration and login using JWT.
- **Roles**: 
  - `User`: Can manage only their own tickets.
  - `Admin`: Can manage all tickets and fetch statistics.
- **Ticket Management**: Create, read, update, and delete tickets.
- **Bonus -> AI Assistant**: Basic natural-language query endpoint `/api/ai/ask` to interact with tickets (e.g. "What is the status of ticket 1?").
- **Pagination and Filtering**: List tickets with limit, skip (pagination), and by status/priority filters.

## Testing
Run the test suite via Pytest:
```
pytest
```
