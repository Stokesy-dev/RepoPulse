from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.demo import seed_demo
from app.routers import health, issues, repos


@asynccontextmanager
async def lifespan(_app):
    if settings.app_env == "demo":
        seed_demo()
    yield


web = Path(__file__).parent / "web"
app = FastAPI(
    title="RepoPulse",
    description="Sync and triage GitHub repository issues.",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(health.router)
app.include_router(repos.router)
app.include_router(issues.router)
app.mount("/assets", StaticFiles(directory=web), name="assets")


@app.get("/", include_in_schema=False)
def dashboard():
    return FileResponse(web / "index.html", media_type="text/html")


@app.get("/dashboard-mode")
def mode():
    return {"sample": settings.app_env == "demo"}
