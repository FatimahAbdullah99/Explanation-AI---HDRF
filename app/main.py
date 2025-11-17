"""FastAPI main application."""
import logging
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse

from app.api import router as api_router
from app.config import settings

# Configure logging
logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

# Initialize FastAPI app
app = FastAPI(
    title="Job Fit Explainer API",
    description="API to explain why a job fits a user using LLM",
    version="1.0.0",
    debug=settings.DEBUG
)

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Initialize Jinja2 templates
templates = Jinja2Templates(directory="app/templates")

# Include API router
app.include_router(api_router)


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Serve the main HTML page.
    
    Args:
        request: FastAPI request object
    
    Returns:
        HTMLResponse with rendered index.html
    """
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
async def health():
    """Health check endpoint.
    
    Returns:
        dict: Health status
    """
    return {"status": "healthy", "service": "job-fit-explainer"}

