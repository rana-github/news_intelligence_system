from app.core.logger import get_logger

async def with_retry(func, retries=2):
    logger = get_logger("core.retry", "with_retry")

    for i in range(retries):
        try:
            return await func()
        except Exception as e:
            logger.warning(f"retry_attempt={i+1} error={e}")
            if i == retries - 1:
                logger.error("retry_failed")
                raise