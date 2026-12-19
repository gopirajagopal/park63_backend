import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from .auth import hash_password
from .database import Base, engine, SessionLocal
from .models import AdminUser
from .routers import announcements, auth, bearers, documents, events, images

app = FastAPI(title="Shriram Park63 API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.environ.get(
        "PARK63_CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(announcements.router)
app.include_router(events.router)
app.include_router(documents.router)
app.include_router(images.router)
app.include_router(bearers.router)


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    with engine.begin() as conn:
        for table in ("announcements", "events"):
            cols = {r[1] for r in conn.execute(text(f"PRAGMA table_info({table})"))}
            if "image_filename" not in cols:
                conn.execute(
                    text(f"ALTER TABLE {table} ADD COLUMN image_filename VARCHAR")
                )
    db = SessionLocal()
    try:
        if not db.query(AdminUser).first():
            db.add(
                AdminUser(
                    username=os.environ.get("PARK63_ADMIN_USER", "admin"),
                    hashed_password=hash_password(
                        os.environ.get("PARK63_ADMIN_PASSWORD", "admin123")
                    ),
                )
            )
            db.commit()
    finally:
        db.close()


@app.get("/api/health")
def health():
    return {"status": "ok"}
