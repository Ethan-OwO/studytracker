from fastapi import FastAPI
from app.db import engine
from app import models
from app.routers import courses, tasks, notes

# Create all tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Study Tracker API",
    description="API for tracking courses, tasks, and notes",
    version="1.0.0"
)

# Include routers
app.include_router(courses.router)
app.include_router(tasks.router)
app.include_router(notes.router)

@app.get("/health")
def health_check():
    """Simple health check endpoint"""
    return {"ok": True}

@app.get("/")
def root():
    """Welcome message"""
    return {
        "message": "Welcome to Study Tracker API",
        "docs": "/docs"
    }