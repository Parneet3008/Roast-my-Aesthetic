"""
Roast My Aesthetic — FastAPI Backend
Main application entry point.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
import uvicorn

from services.database import init_db
from routes.roast import router as roast_router
from routes.auth import router as auth_router
from routes.hall import router as hall_router

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    print("[LIVE] Roast My Aesthetic API is live!")
    print("[URL] Frontend: http://localhost:8000")
    print("[URL] API Docs: http://localhost:8000/docs")
    yield

# Initialize the app
app = FastAPI(
    title="Roast My Aesthetic API",
    description="AI-powered aesthetic roasting service. Drop your moodboard, get diagnosed.",
    version="1.0.0",
    lifespan=lifespan
)

# CORS — allow frontend to communicate
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(roast_router)
app.include_router(auth_router)
app.include_router(hall_router)

# Serve frontend static files
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend")

# Mount static assets
app.mount("/css", StaticFiles(directory=os.path.join(FRONTEND_DIR, "css")), name="css")
app.mount("/js", StaticFiles(directory=os.path.join(FRONTEND_DIR, "js")), name="js")


# Frontend page routes
@app.get("/")
async def serve_home():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))


@app.get("/hall")
async def serve_hall():
    return FileResponse(os.path.join(FRONTEND_DIR, "hall.html"))


@app.get("/auth")
async def serve_auth():
    return FileResponse(os.path.join(FRONTEND_DIR, "auth.html"))


@app.get("/favicon.ico")
async def favicon():
    favicon_path = os.path.join(FRONTEND_DIR, "favicon.ico")
    if os.path.exists(favicon_path):
        return FileResponse(favicon_path)
    return {"status": "no favicon"}


# Health check
@app.get("/api/health")
async def health_check():
    return {
        "status": "alive",
        "message": "Roast My Aesthetic API is running 🔥",
        "version": "1.0.0"
    }


# Removed deprecated startup event handler


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
