from app.core.logger import get_logger

logger = get_logger("learning", "adjust_system")


def adjust_confidence(prediction, evaluation):
    try:
        if not evaluation:
            return prediction

        if not evaluation["correct"]:
            # penalize wrong predictions
            prediction.confidence *= 0.8

        return prediction

    except Exception as e:
        logger.error(f"learning failed error={e}")
        return prediction