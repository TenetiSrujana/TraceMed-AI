import os

from fastapi import FastAPI

from app.api.upload import router as upload_router
from app.api.generate import router as generate_router
from app.api.compare import router as compare_router
from app.api.documents import router as documents_router
from app.api.review import router as review_router
from fastapi.middleware.cors import CORSMiddleware
from app.database.database import Base, engine
from app.database import models  # noqa: F401  (registers the tables)

# Create tables on startup so a fresh setup works
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="TraceMed AI",
    description="AI-powered Medical Requirement Traceability & Test Case Generation",
    version="1.0.0",
)

app.include_router(upload_router)
app.include_router(generate_router)
app.include_router(compare_router)
app.include_router(documents_router)
app.include_router(review_router)

# Let the React frontend call this API.
# FRONTEND_URL is set on the server to the deployed frontend's address.
allowed_origins = ["http://localhost:5173"]
if os.getenv("FRONTEND_URL"):
    allowed_origins.append(os.getenv("FRONTEND_URL").rstrip("/"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Welcome to TraceMed AI",
        "status": "Running"
    }