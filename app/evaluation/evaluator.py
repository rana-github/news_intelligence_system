from app.core.logger import get_logger

logger = get_logger("evaluator", "evaluate")


def evaluate_prediction(prediction, actual):
    try:
        logger.info("evaluating prediction")

        correct_direction = prediction.direction == actual["direction"]

        error = abs(prediction.confidence - (1.0 if correct_direction else 0.0))

        result = {
            "correct": correct_direction,
            "confidence_error": error
        }

        logger.debug(f"evaluation={result}")
        return result

    except Exception as e:
        logger.error(f"evaluation failed error={e}")
        return {}