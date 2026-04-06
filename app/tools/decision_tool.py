from fastmcp.tools import tool
from app.schemas.models import Decision
from app.core.logger import get_logger


@tool
async def decide(prediction):
    logger = get_logger("decision_tool", "decide")

    try:
        logger.info("evaluating decision")
        logger.debug(f"confidence={prediction.confidence}")

        if prediction.confidence > 0.7:
            decision = Decision(
                alert=True,
                priority="high",
                message=f"{prediction.direction} move expected"
            )
        else:
            decision = Decision(
                alert=False,
                priority="low",
                message="No strong signal"
            )

        logger.info(f"decision={decision}")
        return decision

    except Exception as e:
        logger.error(f"decision failed error={e}")
        raise