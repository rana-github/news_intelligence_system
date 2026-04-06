from app.core.logger import get_logger

MAX_CONFIDENCE = 0.95


def calibrate_prediction(prediction, analogs):
    logger = get_logger("calibration", "calibrate_prediction")

    try:
        if not analogs:
            logger.debug("no analogs → skipping calibration")
            return prediction

        logger.info("calibrating prediction using weighted analogs")

        total_weight = 0.0
        aligned_weight = 0.0

        for a in analogs:
            # =========================
            # BASE WEIGHT (confidence)
            # =========================
            base_conf = a.confidence if a.confidence is not None else 0.5

            # =========================
            # OPTIONAL: SIMILARITY WEIGHTING
            # =========================
            similarity = getattr(a, "similarity_score", None)

            if similarity is not None:
                weight = base_conf * similarity
            else:
                weight = base_conf

            total_weight += weight

            if a.direction == prediction.direction:
                aligned_weight += weight

        if total_weight == 0:
            logger.warning("total_weight is zero → skipping calibration")
            return prediction

        ratio = aligned_weight / total_weight

        logger.debug(
            f"aligned_weight={aligned_weight:.2f}, "
            f"total_weight={total_weight:.2f}, "
            f"agreement_ratio={ratio:.2f}, "
            f"analog_count={len(analogs)}"
        )

        # =========================
        # CONFIDENCE ADJUSTMENT
        # =========================
        original_conf = prediction.confidence

        # 🔥 NEW: low sample size handling
        if len(analogs) < 2:
            logger.info("low analog count → applying reduced confidence boost")

            prediction.confidence = min(
                MAX_CONFIDENCE,
                prediction.confidence + 0.05
            )

        else:
            # =========================
            # NORMAL LOGIC
            # =========================
            if ratio > 0.75:
                prediction.confidence = min(
                    MAX_CONFIDENCE,
                    prediction.confidence + 0.1
                )

            elif ratio < 0.4:
                prediction.confidence = max(
                    0.0,
                    prediction.confidence - 0.2
                )

            else:
                prediction.confidence = min(
                    MAX_CONFIDENCE,
                    prediction.confidence + 0.05
                )

        logger.info(
            f"confidence adjusted: {original_conf:.2f} → {prediction.confidence:.2f}"
        )

        return prediction

    except Exception as e:
        logger.error(f"calibration failed error={e}")
        return prediction  # safe fallback