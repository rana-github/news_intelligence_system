from app.core.logger import get_logger

logger = get_logger("outcome_store", "store_outcome")

# In production → DB (Postgres)
OUTCOMES = {}


def store_outcome(event_id: str, actual: dict):
    try:
        logger.info(f"storing outcome for {event_id}")
        OUTCOMES[event_id] = actual
    except Exception as e:
        logger.error(f"store_outcome failed error={e}")