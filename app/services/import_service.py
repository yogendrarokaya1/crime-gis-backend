"""
Import Service
Loads crime_data_kmc.csv into MongoDB in batches.
Runs automatically on first startup.
"""
import pandas as pd
import logging
from app.models.crime_model import (
    Crime, CrimeCategory, SeverityLevel,
    CaseStatus, Resolution, LocationType, GeoPoint
)
from app.core.config import settings

logger = logging.getLogger(__name__)


async def import_csv_to_mongodb():
    """Load CSV into MongoDB. Skips if data already exists."""

    # Check if already imported
    existing = await Crime.count()
    if existing > 0:
        logger.info(f"⏭️  Skipping import — {existing:,} records already in DB")
        return

    logger.info("📂 Starting CSV import...")

    try:
        # ── Load CSV ──────────────────────────────
        df = pd.read_csv(settings.CSV_DATA_PATH)
        logger.info(f"✅ CSV loaded — {len(df):,} records, {len(df.columns)} columns")

        # ── Clean Data ────────────────────────────
        df = clean_dataframe(df)
        logger.info("✅ Data cleaned")

        # ── Insert in Batches ─────────────────────
        batch_size = 1000
        total      = len(df)
        inserted   = 0

        for start in range(0, total, batch_size):
            batch  = df.iloc[start:start + batch_size]
            crimes = []

            for _, row in batch.iterrows():
                crime = build_crime_object(row)
                if crime:
                    crimes.append(crime)

            if crimes:
                await Crime.insert_many(crimes)
                inserted += len(crimes)

            # Log progress every 10 batches
            if (start // batch_size) % 10 == 0:
                pct = round(inserted / total * 100, 1)
                logger.info(f"  Progress: {inserted:,}/{total:,} ({pct}%)")

        logger.info(f"✅ Import complete — {inserted:,} records inserted")

    except FileNotFoundError:
        logger.warning(f"⚠️  CSV not found at: {settings.CSV_DATA_PATH}")
        logger.warning("   Place crime_data_kmc.csv in the data/ folder")
    except Exception as e:
        logger.error(f"❌ Import failed: {e}")
        raise


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and prepare the dataframe."""

    # Replace NaN with None
    df = df.where(pd.notnull(df), None)

    # Remove duplicate incident IDs
    before = len(df)
    df = df.drop_duplicates(subset=["incident_id"])
    if len(df) < before:
        logger.info(f"  Removed {before - len(df)} duplicates")

    # Remove rows with missing coordinates
    df = df.dropna(subset=["latitude", "longitude"])

    # Fix data types
    df["year"]          = df["year"].astype(int)
    df["month"]         = df["month"].astype(int)
    df["hour_of_day"]   = df["hour_of_day"].astype(int)
    df["severity_score"]= df["severity_score"].astype(int)
    df["arrests_made"]  = df["arrests_made"].fillna(0).astype(int)

    return df


def build_crime_object(row) -> Crime | None:
    """Build a Crime object from a CSV row."""
    try:
        return Crime(
            # Identity
            incident_id    = str(row["incident_id"]),
            crime_category = row["crime_category"],
            crime_type     = str(row["crime_type"]),
            severity_level = row["severity_level"],
            severity_score = int(row["severity_score"]),

            # Time
            occurred_date      = str(row["occurred_date"]),
            occurred_time      = str(row["occurred_time"]),
            occurred_datetime  = str(row["occurred_datetime"]),
            reported_datetime  = str(row["reported_datetime"]) if row["reported_datetime"] else None,
            report_delay_hours = float(row["report_delay_hours"]) if row["report_delay_hours"] else None,
            year               = int(row["year"]),
            month              = int(row["month"]),
            month_name         = str(row["month_name"]),
            day_of_week        = str(row["day_of_week"]),
            hour_of_day        = int(row["hour_of_day"]),
            time_of_day        = str(row["time_of_day"]),
            is_weekend         = bool(row["is_weekend"]),
            season             = str(row["season"]),

            # Location
            ward_no       = int(row["ward_no"]),
            locality      = str(row["locality"]),
            location_type = row["location_type"],
            latitude      = float(row["latitude"]),
            longitude     = float(row["longitude"]),
            location      = GeoPoint(
                coordinates=[float(row["longitude"]), float(row["latitude"])]
            ),

            # Police
            nearest_police_station  = str(row["nearest_police_station"]),
            distance_to_station_km  = float(row["distance_to_station_km"]) if row["distance_to_station_km"] else None,
            response_time_min       = float(row["response_time_min"]) if row["response_time_min"] else None,
            reported_via            = str(row["reported_via"]) if row["reported_via"] else None,

            # Victim
            victim_age_group = str(row["victim_age_group"]) if row["victim_age_group"] else None,
            victim_gender    = str(row["victim_gender"]) if row["victim_gender"] else None,

            # Suspect
            suspect_count  = int(row["suspect_count"]) if row["suspect_count"] else None,
            suspect_gender = str(row["suspect_gender"]) if row["suspect_gender"] else None,

            # Incident details
            weapon_used               = str(row["weapon_used"]) if row["weapon_used"] else None,
            injury_level              = str(row["injury_level"]) if row["injury_level"] else None,
            property_stolen_value_npr = int(row["property_stolen_value_npr"]) if row["property_stolen_value_npr"] else 0,
            is_repeat_location        = bool(row["is_repeat_location"]),

            # Case
            case_status  = row["case_status"],
            resolution   = row["resolution"] if row["resolution"] else None,
            arrests_made = int(row["arrests_made"]),
        )
    except Exception as e:
        logger.warning(f"  Skipping row {row.get('incident_id', '?')}: {e}")
        return None