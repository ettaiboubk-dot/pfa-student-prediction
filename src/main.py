import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from src.auth.dependencies import get_current_user
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text, inspect
from src.api.routes import (
    auth, students, grades, notifications,
    interventions, import_csv, dashboard, predictions, users, administration
)
from src.routers import students as students_v2, recommendations
from src.utils.database import engine, Base, SessionLocal
from src.models import user as user_model, student, grade, prediction as pred_model, notification, intervention, log as log_model


def migrate_db():
    """Add missing columns to existing tables (MySQL + SQLite compatible)."""
    inspector = inspect(engine)
    is_mysql = str(engine.url).startswith("mysql")

    migrations = {
        "students": {
            "cne": "VARCHAR(50)" if is_mysql else "TEXT",
            "absences_s1": "FLOAT DEFAULT 0",
            "absences_s2": "FLOAT DEFAULT 0",
            "modules_non_valides": "INT DEFAULT 0",
            "redoublant": "INT DEFAULT 0",
            "photo_url": "VARCHAR(255)" if is_mysql else "TEXT",
        },
        "users": {
            "filiere": "VARCHAR(20)" if is_mysql else "TEXT",
            "student_id": "INT",
            "is_active": "VARCHAR(5)" if is_mysql else "TEXT DEFAULT 'YES'",
        },
        "predictions": {
            "note_predite": "FLOAT",
            "modules_non_valides": "INT DEFAULT 0",
        },
    }

    with engine.begin() as conn:
        for table_name, columns in migrations.items():
            if table_name not in inspector.get_table_names():
                continue
            existing_cols = {c["name"] for c in inspector.get_columns(table_name)}
            for col_name, col_type in columns.items():
                if col_name not in existing_cols:
                    stmt = f"ALTER TABLE {table_name} ADD COLUMN {col_name} {col_type}"
                    try:
                        conn.execute(text(stmt))
                        print(f"[MIGRATE] Added {table_name}.{col_name}")
                    except Exception as e:
                        print(f"[MIGRATE] Skip {table_name}.{col_name}: {e}")
        
        # Fix NULL values in enum columns
        try:
            conn.execute(text("UPDATE users SET is_active = 'YES' WHERE is_active IS NULL"))
            print("[MIGRATE] Fixed NULL values in users.is_active")
        except Exception as e:
            print(f"[MIGRATE] Could not fix is_active column: {e}")
        
        try:
            conn.execute(text("UPDATE users SET role = 'etudiant' WHERE role IS NULL"))
            print("[MIGRATE] Fixed NULL values in users.role")
        except Exception as e:
            print(f"[MIGRATE] Could not fix role column: {e}")
        
        try:
            conn.execute(text("UPDATE recommendations SET statut = 'non_lu' WHERE statut IS NULL"))
            print("[MIGRATE] Fixed NULL values in recommendations.statut")
        except Exception as e:
            print(f"[MIGRATE] Could not fix recommendations.statut column: {e}")


def init_db():
    """Create all tables, migrate existing ones, and seed admin user."""
    Base.metadata.create_all(bind=engine)
    migrate_db()
    email = os.getenv("ADMIN_EMAIL")
    password = os.getenv("ADMIN_PASSWORD")
    if not (email and password):
        return
    from src.models.user import User, RoleEnum
    from passlib.context import CryptContext
    with SessionLocal() as db:
        if not db.query(User).filter(User.email == email).first():
            pwd = CryptContext(schemes=["bcrypt"])
            db.add(User(nom="Admin", prenom="Initial", email=email,
                        hashed_password=pwd.hash(password), role=RoleEnum.super_admin))
            db.commit()

@asynccontextmanager
async def lifespan(app: FastAPI):
    if os.getenv("INIT_DB", "1") == "1":
        init_db()
    from src.services.prediction_service import ml_service
    ml_service.load()
    print("[STARTUP] ML models loaded")
    yield

app = FastAPI(title="PFA Student Prediction API", lifespan=lifespan)

from src.metrics import register_metrics

register_metrics(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Anciens routers
app.include_router(auth.router)
app.include_router(students.router, dependencies=[Depends(get_current_user)])
app.include_router(grades.router)
app.include_router(notifications.router)
app.include_router(interventions.router)
app.include_router(import_csv.router)
app.include_router(dashboard.router, dependencies=[Depends(get_current_user)])
app.include_router(predictions.router, dependencies=[Depends(get_current_user)])
app.include_router(users.router)
app.include_router(administration.router)

# Nouveaux routers avec rôles
app.include_router(students_v2.router)
app.include_router(recommendations.router)

@app.get("/")
def root():
    return {"message": "API opérationnelle"}
@app.get("/health/live")
def live():
    return {"status": "ok"}

@app.get("/health/ready")
def ready():
    from src.services.prediction_service import ml_service
    if len(ml_service.available_models) != 3 or ml_service.scaler is None or ml_service.feature_names is None:
        raise HTTPException(status_code=503, detail="Modèles ML indisponibles")
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return {"status": "ok", "service": "pfa-student"}
