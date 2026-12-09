import os
from pathlib import Path
from fastapi import FastAPI
from sqlalchemy import text
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.auth import signing_key
from app.routers import auth, loads, vehicles, users, routes, bids, messages, notifications, admin

signing_key()

with engine.begin() as connection:
    connection.execute(text("SELECT pg_advisory_xact_lock(759835101)"))
    Base.metadata.create_all(bind=connection)
    connection.execute(text("ALTER TABLE loads ADD COLUMN IF NOT EXISTS from_district VARCHAR(100)"))
    connection.execute(text("ALTER TABLE loads ADD COLUMN IF NOT EXISTS to_district VARCHAR(100)"))
    connection.execute(text("ALTER TABLE vehicles ADD COLUMN IF NOT EXISTS current_district VARCHAR(100)"))

app = FastAPI(
    title="LOADORA Türkiye API",
    description="Türkiye lojistik ve yük yönetimi platformu",
    version="1.1.0"
)

cors_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

@app.middleware("http")
async def security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    if request.url.path.startswith("/api/") and (
        request.headers.get("Authorization") or request.url.path.startswith("/api/auth/")
    ):
        response.headers["Cache-Control"] = "no-store"
    return response


app.include_router(auth.router)
app.include_router(loads.router)
app.include_router(vehicles.router)
app.include_router(users.router)
app.include_router(routes.router)
app.include_router(bids.router)
app.include_router(messages.router)
app.include_router(notifications.router)
app.include_router(admin.router)

@app.get("/")
def root():
    return {"message": "LOADORA Türkiye API v1.1", "status": "online"}


web_root = Path(__file__).resolve().parent.parent
app.mount("/app/src", StaticFiles(directory=web_root / "src"), name="web-assets")


@app.get("/app/", include_in_schema=False)
def web_app():
    return FileResponse(web_root / "index.html")
