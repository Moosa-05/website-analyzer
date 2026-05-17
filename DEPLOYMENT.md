# WebScope AI Deployment Guide

## Prerequisites
- Docker and Docker Compose
- Groq API Key
- PostgreSQL (if not using the embedded docker-compose db)

## Quick Start (Production)

1. Clone the repository.
2. Copy `.env.example` to `.env` and fill in your `GROQ_API_KEY`.
3. Build and launch the containers:

```bash
docker-compose up --build -d
```

This will spin up:
- **db**: PostgreSQL instance
- **backend**: Python FastAPI server (port 8000 internal)
- **frontend**: Nginx serving the Vite/React application (port 80 external)

## Database Migrations
Migrations are handled automatically on startup by the backend container using Alembic. If you need to run them manually:
```bash
docker-compose exec backend alembic upgrade head
```

## Environment Variables
- `DATABASE_URL`: Connection string (PostgreSQL recommended).
- `GROQ_API_KEY`: Required for AI insights.
- `MAX_CONCURRENT_BROWSERS`: Limits RAM usage. Recommend 3-5 per GB of RAM.

## System Health
Check backend health and metrics at: `http://<your-ip>/api/system/health`
