from langchain_core.runnables import RunnableLambda

from app.chains.signal_chain import signal_chain
from app.chains.context_chain import context_chain
from app.chains.prediction_chain import prediction_chain

from app.core.guardrails import validate_signal, validate_prediction
from app.core.retry import with_retry
from app.core.logger import get_logger


# =========================
# PIPELINE FUNCTION
# =========================
async def run_pipeline(inputs: dict):
    logger = get_logger("full_pipeline", "run_pipeline")

    try:
        logger.info("pipeline started")
        logger.debug(f"inputs={inputs}")

        # =========================
        # Step 1: Signal Extraction
        # =========================
        logger.info("step=signal_extraction")

        signal = await with_retry(lambda: signal_chain.ainvoke(inputs))

        logger.debug(f"signal={signal}")

        validate_signal(signal)

        # =========================
        # Step 2: Context Enrichment
        # =========================
        logger.info("step=context_enrichment")

        context_output = context_chain.invoke({
            "text": inputs.get("text"),
            "signal": signal
        })

        logger.debug(f"context_output={context_output}")

        # =========================
        # Step 3: Prediction
        # =========================
        logger.info("step=prediction")

        prediction = await with_retry(
            lambda: prediction_chain.ainvoke({
                "signal": context_output["signal"],
                "context": context_output["context"],
                "analogs": context_output["analogs"]
            })
        )

        logger.debug(f"prediction={prediction}")

        validate_prediction(prediction)

        # =========================
        # Final Output
        # =========================
        result = {
            "signal": signal,
            "context": context_output["context"],
            "analogs": context_output["analogs"],
            "prediction": prediction
        }

        logger.info("pipeline completed successfully")
        return result

    except Exception as e:
        logger.error(f"pipeline failed error={e}")
        raise


# =========================
# LCEL WRAPPER
# =========================
pipeline = RunnableLambda(run_pipeline)