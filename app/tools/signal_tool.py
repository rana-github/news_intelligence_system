from fastmcp.tools import tool
from app.chains.signal_chain import signal_chain
from app.core.guardrails import validate_signal
from app.core.retry import with_retry
from app.core.logger import get_logger


@tool
async def extract_signal(data: dict):
    logger = get_logger("signal_tool", "extract_signal")

    try:
        logger.info("start signal extraction")
        logger.debug(f"input={data}")

        signal = await with_retry(lambda: signal_chain.ainvoke(data))

        logger.debug(f"output={signal}")

        validate_signal(signal)

        logger.info("signal extraction success")
        return signal

    except Exception as e:
        logger.error(f"signal extraction failed error={e}")
        raise