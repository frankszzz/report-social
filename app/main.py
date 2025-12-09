from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routes import router as api_router
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Marketing Analytics Dashboard API",
    description="API for fetching and analyzing marketing data from multiple sources.",
    version="1.0.0"
)

# Include API routes
app.include_router(api_router)

# CORS Configuration
origins = [
    "http://localhost:8501",  # Streamlit
    "http://localhost:3000",  # React/Next (if used)
    "*"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup():
    logger.info("Starting up Marketing Analytics API...")
    # In production, use Alembic for migrations. For dev, we can create tables here if needed,
    # but we are using schema.sql in docker-compose for init.
    pass

@app.on_event("shutdown")
async def shutdown():
    logger.info("Shutting down...")

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.get("/")
async def root():
    return {"message": "Welcome to the Marketing Analytics API"}
