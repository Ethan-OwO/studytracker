from fastapi import FastAPI

app = FastAPI(
    title="Study Tracker API",
    description="API for tracking courses, tasks, and notes",
    version="1.0.0"
)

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