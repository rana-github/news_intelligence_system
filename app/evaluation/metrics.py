from app.core.logger import get_logger

logger = get_logger("metrics", "compute_metrics")


def compute_metrics(evaluations: list):
    try:
        total = len(evaluations)
        if total == 0:
            return {}

        accuracy = sum(e["correct"] for e in evaluations) / total

        avg_conf_error = sum(e["confidence_error"] for e in evaluations) / total

        return {
            "accuracy": accuracy,
            "avg_confidence_error": avg_conf_error
        }

    except Exception as e:
        logger.error(f"metrics failed error={e}")
        return {}