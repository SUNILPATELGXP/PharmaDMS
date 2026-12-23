from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.database.db import engine, get_db
from app.core.config import settings
from app.routers.auth import router as auth_router
from app.routers.rbac_test import router as rbac_router
from app.routers.admin_users import router as admin_router
from app.routers.departments import router as department_router
from app.routers.documents import router as document_router
from app.routers.workflows import router as workflow_router
from app.routers.document_activity import router as documentActive_router
from app.routers import sop_pdf

app = FastAPI(title="Pharma DMS API",
    description="Document Management System",
    version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(rbac_router)
app.include_router(admin_router)
app.include_router(department_router)
app.include_router(document_router)
app.include_router(workflow_router)
app.include_router(documentActive_router)
app.include_router(sop_pdf.router)

@app.get("/")
def home():
    return {"message" : "Welcome to Pharma DMS API"}

@app.get("/health")
def check_health():
    return {
        "status" : "healthy",
        "application" : "Pharma DMS"
    }

@app.get("/db_health")
def db_health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {
            "database" : "Connected",
            "status" : "healthy"
        }     
    except Exception:
        return {
            "database" : "Disconnected",
            "status" : "Unhealthy"
        }

@app.get("/test_db")
def testingDb(db:Session= Depends(get_db)):
    result = db.execute(text("SELECT 1"))

    return {
        "message" : "Database Session Working",
        "result" : result.scalar()
    }       




