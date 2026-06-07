from beanie import Document
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


# ── Crime Category ────────────────────────────
class CrimeCategory(str, Enum):
    TRAFFIC_INCIDENT   = "Traffic Incident"
    PUBLIC_DISTURBANCE = "Public Disturbance"
    THEFT              = "Theft"
    VEHICLE_THEFT      = "Vehicle Theft"
    FRAUD_CYBERCRIME   = "Fraud/Cybercrime"
    VANDALISM          = "Vandalism"
    ASSAULT            = "Assault"
    HARASSMENT         = "Harassment"
    ROBBERY            = "Robbery"
    BURGLARY           = "Burglary"
    DRUG_OFFENSE       = "Drug Offense"
    DOMESTIC_VIOLENCE  = "Domestic Violence"
    MISSING_PERSON     = "Missing Person"
    SMUGGLING          = "Smuggling/Contraband"
    KIDNAPPING         = "Kidnapping"
    HOMICIDE           = "Homicide"


# ── Severity Level ────────────────────────────
class SeverityLevel(str, Enum):
    PETTY    = "Petty"
    MINOR    = "Minor"
    MODERATE = "Moderate"
    SERIOUS  = "Serious"
    SEVERE   = "Severe"


# ── Case Status ───────────────────────────────
class CaseStatus(str, Enum):
    REPORTED            = "Reported"
    UNDER_INVESTIGATION = "Under Investigation"
    CHARGE_SHEETED      = "Charge Sheeted"
    CLOSED_RESOLVED     = "Closed - Resolved"
    CLOSED_UNRESOLVED   = "Closed - Unresolved"
    COLD_CASE           = "Cold Case"


# ── Resolution ────────────────────────────────
class Resolution(str, Enum):
    ARREST_MADE = "Arrest Made"
    NO_ARREST   = "No Arrest"
    PENDING     = "Pending"
    UNSOLVED    = "Unsolved"


# ── Location Type ─────────────────────────────
class LocationType(str, Enum):
    COMMERCIAL    = "Commercial/Market"
    RESIDENTIAL   = "Residential"
    STREET        = "Street/Road Junction"
    GOVERNMENT    = "Government/Office"
    TRANSPORT_HUB = "Public Transport Hub"
    ENTERTAINMENT = "Entertainment/Nightlife"
    EDUCATIONAL   = "Educational"
    TOURIST       = "Tourist Area"
    PARK          = "Park/Open Space"


# ── GeoJSON Point ─────────────────────────────
class GeoPoint(BaseModel):
    type:        str        = "Point"
    coordinates: List[float]


# ── Crime Model ───────────────────────────────
class Crime(Document):
    # Identity
    incident_id:    str
    crime_category: CrimeCategory
    crime_type:     str
    severity_level: SeverityLevel
    severity_score: int             = Field(ge=1, le=5)

    # Time
    occurred_date:      str
    occurred_time:      str
    occurred_datetime:  str
    reported_datetime:  Optional[str]   = None
    report_delay_hours: Optional[float] = None
    year:               int
    month:              int
    month_name:         str
    day_of_week:        str
    hour_of_day:        int
    time_of_day:        str
    is_weekend:         bool
    season:             str

    # Location
    ward_no:       int          = Field(ge=1, le=32)
    locality:      str
    location_type: LocationType
    latitude:      float
    longitude:     float
    location:      GeoPoint

    # Police
    nearest_police_station:   str
    distance_to_station_km:   Optional[float] = None
    response_time_min:        Optional[float] = None
    reported_via:             Optional[str]   = None

    # Victim
    victim_age_group: Optional[str] = None
    victim_gender:    Optional[str] = None

    # Suspect
    suspect_count:  Optional[int] = None
    suspect_gender: Optional[str] = None

    # Incident details
    weapon_used:               Optional[str] = None
    injury_level:              Optional[str] = None
    property_stolen_value_npr: Optional[int] = None
    is_repeat_location:        bool          = False

    # Case
    case_status:  CaseStatus           = CaseStatus.REPORTED
    resolution:   Optional[Resolution] = None
    arrests_made: int                  = 0

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name    = "crimes"
        indexes = [
            "ward_no",
            "crime_category",
            "crime_type",
            "case_status",
            "year",
            "locality",
            [("location", "2dsphere")],
        ]