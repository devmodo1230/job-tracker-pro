"""FastAPI entry point. Run with: uvicorn app.main:app --reload"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.routers import applications, companies, health, pages

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title=get_settings().app_name)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

# JSON API routers go under /api; HTML page routers have no prefix.
app.include_router(health.router)
app.include_router(companies.router)
app.include_router(applications.router)
app.include_router(pages.router)
