# Ticket Management System API

A high-performance Ticket Management System built with **FastAPI** and **SQLAlchemy**. This system features Role-Based Access Control (RBAC), automated documentation, and an experimental AI Assistant for natural language querying.

## 🚀 Key Features
- **Secure Authentication**: JWT-based auth with password hashing (Bcrypt).
- **Role-Based Access**: 
  - **Admin**: Can manage all tickets and view global system statistics.
  - **User**: Can create and manage only their personal tickets.
- **AI Ticket Assistant**: An intelligent endpoint that parses natural language to retrieve ticket status and summaries.
- **Advanced Filtering**: Support for pagination, search, and status/priority filtering.
- **Automated Docs**: Interactive Swagger UI available at `/docs`.

## 🛠️ Tech Stack
- **Framework**: FastAPI (Python 3.x)
- **Database**: SQLite (SQLAlchemy ORM)
- **Security**: Python-Jose (JWT), Passlib
- **Validation**: Pydantic v2

## 📦 Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone <your-repo-url>
   cd ticket-management-api