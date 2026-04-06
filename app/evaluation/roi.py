def compute_roi(predictions_with_outcomes):
    pnl = 0

    for p, actual in predictions_with_outcomes:
        if p.direction == actual["direction"]:
            pnl += abs(actual["magnitude"])
        else:
            pnl -= abs(actual["magnitude"])

    return pnl