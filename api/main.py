"""
FastAPI application: REST backend for exam prep bot.
Shared logic with bot handlers via core/ functions.
"""

import logging
from fastapi import FastAPI, Request, Depends
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv

from .routes import router
from core.ai_client import AIClient
from db.client import DatabaseClient

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Exam Prep Bot API",
    description="REST API for Indian exam preparation",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize clients
def init_clients():
    """Initialize database and AI clients."""
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")
    anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
    groq_api_key = os.getenv("GROQ_API_KEY")
    groq_model = os.getenv("GROQ_MODEL") or "llama-3.1-8b-instant"
    
    if not all([supabase_url, supabase_key]) or not (anthropic_api_key or groq_api_key):
        raise ValueError(
            "Missing required environment variables: SUPABASE_URL, SUPABASE_KEY, and either ANTHROPIC_API_KEY or GROQ_API_KEY"
        )
    
    db_client = DatabaseClient(supabase_url, supabase_key)
    ai_client = AIClient(
        api_key=anthropic_api_key,
        groq_api_key=groq_api_key,
        groq_model=groq_model
    )
    
    return db_client, ai_client


# Dependency injection
async def get_db_client() -> DatabaseClient:
    """Get database client instance."""
    if not hasattr(app.state, 'db_client'):
        app.state.db_client, app.state.ai_client = init_clients()
    return app.state.db_client


async def get_ai_client() -> AIClient:
    """Get AI client instance."""
    if not hasattr(app.state, 'ai_client'):
        app.state.db_client, app.state.ai_client = init_clients()
    return app.state.ai_client


# Include routes
app.include_router(router, prefix="/api/v1")


# Exception handlers
@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize clients on startup."""
    try:
        app.state.db_client, app.state.ai_client = init_clients()
        logger.info("Application startup complete")
    except Exception as e:
        logger.error(f"Startup error: {e}")
        raise


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Application shutdown")


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=port,
        reload=os.getenv("ENV") == "development"
    )
