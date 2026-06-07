from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.config import settings
from app.database import connect_db, disconnect_db
from app.services.import_service import import_csv_to_mongodb
from app.routes.auth_routes import router as auth_router
import logging

logging.basicConfig(
    level   = logging.INFO,
    format  = "%(asctime)s  %(levelname)s  %(message)s"
)
logger = logging.getLogger(__name__)


# ── Startup & Shutdown ────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 Starting Crime GIS API...")
    await connect_db()
    await import_csv_to_mongodb()
    logger.info("✅ API Ready → http://localhost:8000/docs")
    yield
    await disconnect_db()
    logger.info("👋 Shutdown complete")


# ── App ───────────────────────────────────────
app = FastAPI(
    title       = settings.APP_NAME,
    version     = settings.APP_VERSION,
    description = "Crime Analysis & Hotspot Mapping System — KMC",
    docs_url    = "/docs",
    lifespan    = lifespan,
)

# ── CORS ──────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins     = settings.origins_list,
    allow_credentials = True,
    allow_methods     = ["*"],
    allow_headers     = ["*"],
)

# ── Routes ────────────────────────────────────
app.include_router(auth_router)

# ── Health Check ──────────────────────────────
@app.get("/", tags=["Health"])
async def root():
    return {
        "app":     settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status":  "running ✅",
        "docs":    "http://localhost:8000/docs",
    }

@app.get("/health", tags=["Health"])
async def health():
    return {"status": "ok"}