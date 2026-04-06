from fastmcp.tools import tool
from app.memory.vector_store import retrieve_analogs
from app.schemas.models import EnrichedSignal
from app.core.logger import get_logger


@tool
async def enrich_signal(signal, text: str):
    logger = get_logger("context_tool", "enrich_signal")

    try:
        logger.info(f"enriching signal for {signal.company}")

        analogs = retrieve_analogs(text)

        logger.debug(f"analogs={analogs}")

        return EnrichedSignal(
            signal=signal,
            context={"sector": "tech", "macro": "neutral"},
            analogs=analogs
        )

    except Exception as e:
        logger.error(f"context enrichment failed error={e}")
        raise