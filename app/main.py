from fastmcp import FastMCP
from fastmcp.tools import tool

from app.tools.ingest_tool import ingest_event
from app.tools.normalize_tool import normalize_event
from app.tools.signal_tool import extract_signal
from app.tools.context_tool import enrich_signal
from app.tools.predict_tool import predict
from app.tools.decision_tool import decide
from app.memory.vector_store import store_event

from app.core.logger import set_trace_id, get_logger

mcp = FastMCP(name="news-intelligence")


@tool
async def analyze_news(text: str):
    trace_id = set_trace_id()
    logger = get_logger("main", "analyze_news")

    try:
        logger.info(f"pipeline start text={text}")

        raw = await ingest_event(text)
        norm = await normalize_event(raw)
        signal = await extract_signal(norm)
        enriched = await enrich_signal(signal, text)
        pred = await predict(enriched)
        decision = await decide(pred)

        store_event(text, {
            "signal": signal.dict(),
            "prediction": pred.dict()
        })

        logger.info("pipeline completed")

        return {
            "signal": signal,
            "prediction": pred,
            "decision": decision
        }

    except Exception as e:
        logger.error(f"pipeline failed error={e}")
        raise


mcp.add_tool(analyze_news)


if __name__ == "__main__":
    mcp.run()