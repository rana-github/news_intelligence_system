from fastmcp.tools import tool
from app.core.logger import get_logger


@tool
async def normalize_event(event):
    logger = get_logger("normalize_tool", "normalize_event")

    try:
        logger.info("normalizing event")
        clean_text = event.text.strip()

        logger.debug(f"text={clean_text[:100]}")

        return {
            "event_id": event.event_id,
            "text": clean_text,
            "priority": "high",
            "source": event.source
        }

    except Exception as e:
        logger.error(f"normalization failed error={e}")
        raise