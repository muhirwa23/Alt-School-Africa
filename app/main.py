from fastapi import FastAPI
from app.api.router import api_router
from app.db.base import Base
from app.db.session import engine

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Course Enrollment Platform",
    description="Secure course enrollment system with RBAC",
    version="1.0.0"
)

app.include_router(api_router)

@app.get("/")
def health_check():
    return {"status": "API is alive", "docs": "/docs"}