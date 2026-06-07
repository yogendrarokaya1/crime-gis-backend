from beanie import Document
from pydantic import Field
from typing import Optional
from datetime import datetime


class Ward(Document):
    # Identity
    ward_no:   int   = Field(ge=1, le=32)
    ward_name: str
    ward_type: str   # tourist, commercial, residential, etc.

    # Geography
    area_km2:     float
    population:   int
    centroid_lat: float  # center latitude
    centroid_lng: float  # center longitude

    # Crime Stats (computed from crime data)
    total_crimes:  int   = 0
    crime_density: float = 0.0  # crimes per km²

    # Safety Scores (0-100, higher = safer)
    overall_score:  float = 0.0
    resident_score: float = 0.0  # safe for residents?
    tourist_score:  float = 0.0  # safe for tourists?
    business_score: float = 0.0  # safe for business?

    # Safety Categories
    overall_category:  str = "Unknown"  # Very Safe / Safe / Moderate / High Risk
    resident_category: str = "Unknown"
    tourist_category:  str = "Unknown"
    business_category: str = "Unknown"

    # Top crime in this ward
    top_crime: Optional[str] = None

    # Updated when analysis runs
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name    = "wards"
        indexes = ["ward_no"]