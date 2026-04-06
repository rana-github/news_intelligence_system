from fastmcp.tools import tool
from app.schemas.models import RawEvent
from app.core.logger import get_logger
import uuid


@tool
async def ingest_event(text: str, source: str = "manual"):
    logger = get_logger("ingest_tool", "ingest_event")

    try:
        logger.info("ingesting event")
        logger.debug(f"text={text[:100]}")

        return RawEvent(
            event_id=str(uuid.uuid4()),
            text=text,
            source=source
        )

    except Exception as e:
        logger.error(f"ingestion failed error={e}")
        raise