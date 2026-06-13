import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.logging import setup_logging
from app.api import api_router

# Initialize structured logging
setup_logging()
logger = logging.getLogger(__name__)

# Initialize FastAPI application
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Enterprise REST API for Customer Complaint Resolution powered by Google ADK agentic workflows and Vertex AI Evaluation.",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Set to specific domains in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/", tags=["health"])
async def root():
    """Welcome and health-check endpoint."""
    return {
        "status": "online",
        "service": settings.PROJECT_NAME,
        "api_docs": f"{settings.API_V1_STR}/docs" if not app.openapi_url else "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    # Start web server on localhost:8000
    logger.info(f"Starting {settings.PROJECT_NAME} server on port 8000")
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
