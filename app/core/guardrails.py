from app.schemas.models import Signal, Prediction
from app.core.logger import get_logger


# =========================
# SIGNAL VALIDATION
# =========================
def validate_signal(signal: Signal):
    logger = get_logger("guardrails", "validate_signal")

    try:
        logger.info("validating signal")
        logger.debug(f"signal={signal}")

        # Basic validation
        if not signal.company:
            raise ValueError("Missing company")

        if not signal.event_type:
            raise ValueError("Missing event_type")

        # Semantic validation
        if signal.impact_level == "high" and abs(signal.sentiment) < 0.2:
            raise ValueError("Inconsistent: high impact but weak sentiment")

        if signal.impact_level == "low" and abs(signal.sentiment) > 0.7:
            logger.warning("Possible mismatch: low impact but strong sentiment")

        # Sentiment sanity
        if not (-1 <= signal.sentiment <= 1):
            raise ValueError("Sentiment out of bounds")

        logger.info("signal validation passed")

    except Exception as e:
        logger.error(f"signal validation failed error={e}")
        raise


# =========================
# PREDICTION VALIDATION
# =========================
def validate_prediction(pred: Prediction):
    logger = get_logger("guardrails", "validate_prediction")

    try:
        logger.info("validating prediction")
        logger.debug(f"prediction={pred}")

        # Required fields
        if pred.direction not in ["up", "down"]:
            raise ValueError("Invalid direction")

        if not pred.magnitude:
            raise ValueError("Missing magnitude")

        if not pred.timeframe:
            raise ValueError("Missing timeframe")

        # Confidence checks
        if not (0 <= pred.confidence <= 1):
            raise ValueError("Confidence out of range")

        if pred.confidence < 0.3:
            raise ValueError("Low confidence prediction")

        # Reasoning sanity
        if not pred.reasoning or len(pred.reasoning) < 10:
            raise ValueError("Weak reasoning")

        if "unknown" in pred.reasoning.lower():
            raise ValueError("Uncertain reasoning detected")

        # Soft warning (not failure)
        if pred.confidence > 0.9 and "maybe" in pred.reasoning.lower():
            logger.warning("High confidence but uncertain language")

        logger.info("prediction validation passed")

    except Exception as e:
        logger.error(f"prediction validation failed error={e}")
        raise