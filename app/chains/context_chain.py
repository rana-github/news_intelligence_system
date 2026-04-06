from langchain_core.runnables import RunnableLambda

from app.memory.vector_store import retrieve_analogs
from app.core.logger import get_logger


# =========================
# CONTEXT BUILDER FUNCTION
# =========================
def build_context(inputs: dict):
    logger = get_logger("context_chain", "build_context")

    try:
        logger.info("building context")
        logger.debug(f"inputs={inputs}")

        text = inputs.get("text")
        signal = inputs.get("signal")

        if not text:
            raise ValueError("Missing text for context")
        if not signal:
            raise ValueError("Missing signal for context")

        # =========================
        # Retrieve analogs (RAG)
        # =========================
        analogs = retrieve_analogs(text)

        logger.debug(f"analogs={analogs}")

        # =========================
        # Add contextual features
        # =========================
        context = {
            "sector": "tech",          # TODO: dynamic sector mapping
            "macro": "neutral",        # TODO: integrate macro service
            "confidence_hint": (
                "strong" if signal.impact_level == "high" else "moderate"
            )
        }

        logger.debug(f"context={context}")

        # =========================
        # Final enriched output
        # =========================
        result = {
            "text": text,
            "signal": signal,
            "context": context,
            "analogs": analogs
        }

        logger.info("context build success")
        return result

    except Exception as e:
        logger.error(f"context build failed error={e}")

        # ✅ Safe fallback (important for resilience)
        return {
            "text": inputs.get("text", ""),
            "signal": inputs.get("signal"),
            "context": {},
            "analogs": []
        }


# =========================
# LCEL CHAIN
# =========================
context_chain = RunnableLambda(build_context)