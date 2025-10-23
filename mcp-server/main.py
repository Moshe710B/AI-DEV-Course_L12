#!/usr/bin/env python3
"""
MCP Server - Model Context Protocol Server for Gmail API

A local web server that manages Gmail API authentication and data fetching,
providing a secure backend for AI agents to access Gmail data.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.routers import router
from app.utils import setup_logging
from app.config import validate_config

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("=" * 60)
    logger.info("MCP Server Starting")
    logger.info(f"Version: {__version__}")
    logger.info("=" * 60)

    try:
        validate_config()
        logger.info("Configuration validated successfully")
    except Exception as e:
        logger.error(f"Configuration validation failed: {e}")
        raise

    logger.info("MCP Server started successfully")
    logger.info("API documentation available at: http://127.0.0.1:8000/docs")

    yield

    # Shutdown
    logger.info("MCP Server shutting down")
    logger.info("=" * 60)


# Create FastAPI application
app = FastAPI(
    title="MCP Server",
    description="Model Context Protocol Server for Gmail API",
    version=__version__,
    lifespan=lifespan
)

# Configure CORS (localhost only for security)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8000",
        "http://127.0.0.1:8000"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


# Exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler for unhandled errors."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": "An unexpected error occurred. Please check server logs.",
            "timestamp": None
        }
    )


# Include routers
app.include_router(router)


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with server information."""
    return {
        "name": "MCP Server",
        "version": __version__,
        "description": "Model Context Protocol Server for Gmail API",
        "endpoints": {
            "health": "/health",
            "auth_status": "/auth/status",
            "auth_start": "/auth/start",
            "auth_callback": "/auth/callback",
            "fetch_emails": "/fetch-emails",
            "docs": "/docs"
        }
    }


if __name__ == "__main__":
    import uvicorn
    from app.config import SERVER_HOST, SERVER_PORT, SERVER_RELOAD

    logger.info(f"Starting server on {SERVER_HOST}:{SERVER_PORT}")

    uvicorn.run(
        "main:app",
        host=SERVER_HOST,
        port=SERVER_PORT,
        reload=SERVER_RELOAD,
        log_level="info"
    )
