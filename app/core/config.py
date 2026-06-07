from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # ── Application ────────────────────────────
    APP_NAME: str        = "Crime Analysis & Hotspot Mapping System"
    APP_VERSION: str     = "1.0.0"
    DEBUG: bool          = True

    # ── Server ─────────────────────────────────
    HOST: str            = "0.0.0.0"
    PORT: int            = 8000

    # ── MongoDB ────────────────────────────────
    MONGODB_URL: str     = "mongodb://localhost:27017"
    DATABASE_NAME: str   = "crime_gis_kathmandu"

    # ── JWT ────────────────────────────────────
    SECRET_KEY: str      = "crime-gis-kathmandu-secret-key-2025"
    ALGORITHM: str       = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # ── CORS ───────────────────────────────────
    ALLOWED_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    # ── Data ───────────────────────────────────
    CSV_DATA_PATH: str   = "data/kathmandu_crime_data.csv"

    @property
    def origins_list(self) -> List[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",")]

    class Config:
        env_file = ".env"
        extra    = "ignore"


settings = Settings()