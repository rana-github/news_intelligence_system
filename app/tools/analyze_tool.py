from fastmcp.tools import tool

from app.tools.ingest_tool import ingest_event
from app.tools.normalize_tool import normalize_event
from app.tools.signal_tool import extract_signal
from app.tools.context_tool import enrich_signal
from app.tools.predict_tool import predict
from app.tools.decision_tool import decide

from app.memory.vector_store import store_event

from app.core.logger import set_trace_id, get_logger


@tool
async def analyze_news(text: str):
    """
    End-to-end pipeline:
    Ingest → Normalize → Signal → Context → Predict → Decide
    """

    trace_id = set_trace_id()
    logger = get_logger("analyze_tool", "analyze_news")

    try:
        logger.info(f"[START] pipeline text={text}")

        # 1. Ingestion
        raw = await ingest_event(text)
        logger.debug(f"[INGEST] raw_event={raw}")

        # 2. Normalization
        norm = await normalize_event(raw)
        logger.debug(f"[NORMALIZE] norm={norm}")

        # 3. Signal Extraction
        signal = await extract_signal(norm)
        logger.debug(f"[SIGNAL] signal={signal}")

        # 4. Context + Memory
        enriched = await enrich_signal(signal, text)
        logger.debug(f"[CONTEXT] enriched={enriched}")

        # 5. Prediction
        pred = await predict(enriched)
        logger.debug(f"[PREDICT] prediction={pred}")

        # 6. Decision
        decision = await decide(pred)
        logger.debug(f"[DECISION] decision={decision}")

        # 7. Store in memory
        store_event(text, {
            "signal": signal.dict(),
            "prediction": pred.dict()
        })

        logger.info("[END] pipeline completed successfully")

        return {
            "trace_id": trace_id,
            "signal": signal,
            "prediction": pred,
            "decision": decision
        }

    except Exception as e:
        logger.error(f"[ERROR] pipeline failed error={e}")
        raise