from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from app.core.config import settings
from app.models.user_model import User
from app.models.crime_model import Crime
from app.models.ward_model import Ward
import logging

logger = logging.getLogger(__name__)


class Database:
    client = None
    db     = None

db_instance = Database()


async def connect_db():
    """Connect to MongoDB and initialise all models."""
    try:
        db_instance.client = AsyncIOMotorClient(settings.MONGODB_URL)
        db_instance.db     = db_instance.client[settings.DATABASE_NAME]

        await init_beanie(
            database        = db_instance.db,
            document_models = [User, Crime, Ward]
        )

        # Spatial index for GIS queries
        await db_instance.db["crimes"].create_index(
            [("location", "2dsphere")]
        )

        logger.info(f"✅ MongoDB connected → {settings.DATABASE_NAME}")

    except Exception as e:
        logger.error(f"❌ MongoDB connection failed: {e}")
        raise


async def disconnect_db():
    """Close MongoDB connection."""
    if db_instance.client:
        db_instance.client.close()
        logger.info("MongoDB disconnected")


def get_db():
    return db_instance.db