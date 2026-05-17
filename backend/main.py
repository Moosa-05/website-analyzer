import sys
import asyncio

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

import logging
from pythonjsonlogger import jsonlogger
import os
import psutil
from dotenv import load_dotenv

if sys.version_info.major != 3 or sys.version_info.minor != 12:
    if sys.version_info >= (3, 13):
        logging.warning("Python 3.13+ detected. Playwright stability is not guaranteed.")
    else:
        logging.warning(f"Python 3.12 is strictly recommended. Current version: {sys.version_info.major}.{sys.version_info.minor}")

# Load environment variables first
from backend.core.config import settings

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from backend.api.routes import router

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

# Ensure logs and storage directories exist
os.makedirs("logs", exist_ok=True)
os.makedirs("storage/snapshots", exist_ok=True)
os.makedirs("storage/screenshots", exist_ok=True)

# Configure structured JSON logging
logger = logging.getLogger()
logger.setLevel(getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO))
logHandler = logging.FileHandler('logs/system.log')
formatter = jsonlogger.JsonFormatter('%(asctime)s %(levelname)s %(name)s %(message)s')
logHandler.setFormatter(formatter)
logger.addHandler(logHandler)
# Also log to stdout
streamHandler = logging.StreamHandler()
streamHandler.setFormatter(formatter)
logger.addHandler(streamHandler)

from contextlib import asynccontextmanager

from backend.services.browser_pool import browser_pool

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup validation checks
    logger.info("Initializing WebScope AI Backend...")
    
    # 1. Check GROQ API KEY
    if not settings.GROQ_API_KEY or "your_groq_api_key_here" in settings.GROQ_API_KEY:
        logger.error("CRITICAL: GROQ_API_KEY is not set correctly. AI extraction will fail.")
        
    # 2. Database Migrations
    logger.info("Running database migrations...")
    try:
        from alembic.config import Config
        from alembic import command
        alembic_cfg = Config("alembic.ini")
        # Run migrations synchronously in a thread
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, command.upgrade, alembic_cfg, "head")
        logger.info("Database migrations complete.")
    except Exception as e:
        logger.error(f"Failed to run database migrations: {e}")
        
    # 3. Start Browser Pool
    logger.info("Starting browser pool...")
    await browser_pool.start()
        
    yield
    
    # Shutdown logic
    logger.info("Shutting down WebScope AI Backend...")
    await browser_pool.close()

from backend.core.security import limiter
app = FastAPI(
    title="WebScope AI API", 
    description="API for futuristic AI-powered Website Analyzer",
    lifespan=lifespan
)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

# Configure CORS dynamically for deployment
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")
app.mount("/storage", StaticFiles(directory="storage"), name="storage")

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected error occurred. Please try again later."}
    )

@app.get("/")
def root():
    return {"message": "Welcome to WebScope AI API"}

@app.get("/health")
@app.get("/api/health")
def healthcheck():
    return {"status": "ok"}

import sys
import asyncio

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=False, loop="asyncio")
