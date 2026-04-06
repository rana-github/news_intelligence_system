from fastmcp.tools import tool
from app.chains.prediction_chain import prediction_chain
from app.core.guardrails import validate_prediction
from app.core.retry import with_retry
from app.core.logger import get_logger
from app.core.calibration import calibrate_prediction

@tool
async def predict(enriched):
    logger = get_logger("predict_tool", "predict")

    try:
        logger.info("running prediction")
        logger.debug(f"input_signal={enriched.signal}")

        pred = await with_retry(lambda: prediction_chain.ainvoke({
            "signal": enriched.signal,
            "context": enriched.context,
            "analogs": enriched.analogs
        }))

        pred = calibrate_prediction(pred, enriched.analogs)

        logger.debug(f"output={pred}")

        validate_prediction(pred)

        logger.info("prediction success")
        return pred

    except Exception as e:
        logger.error(f"prediction failed error={e}")
        raise