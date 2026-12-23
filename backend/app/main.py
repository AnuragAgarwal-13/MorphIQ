from fastapi import FastAPI
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from app.core.config import settings
from app.core.database import engine
from app.ml.predictor import load_model
from sqlalchemy import text
from fastapi.middleware.cors import CORSMiddleware
from app.api.feedback import router as feedback_router

from app.api.intent import router as intent_router
from app.api.analytics import router as analytics_router
from app.api.workspace import router as workspace_router


app = FastAPI(
    title="MorphIQ IT Operations API",
    description="AI-Powered Intent-Driven Adaptive Workspace",
    version="3.1.0"
)


app.include_router(intent_router)
app.include_router(analytics_router)
app.include_router(workspace_router)
app.include_router(feedback_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"]
)


@app.get("/")
def root():
    return {
        "application": "MorphIQ",
        "message": "Backend initialized successfully",
        "version": "3.1.0"
    }


@app.get("/health")
def health_check():
    with engine.connect() as connection:
        connection.execute(text("SELECT id FROM incidents LIMIT 1"))
    return {"status": "healthy", "database_mode": settings.DB_MODE, "model_version": load_model()["version"]}


@app.exception_handler(SQLAlchemyError)
async def database_error(_request, _exc):
    return JSONResponse(status_code=503, content={
        "detail": "Database unavailable. Check the connection and run schema setup."
    })
