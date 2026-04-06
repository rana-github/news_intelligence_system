from loguru import logger
import sys
import uuid
from contextvars import ContextVar

trace_id_var = ContextVar("trace_id", default="-")


def set_trace_id():
    trace_id = str(uuid.uuid4())[:8]
    trace_id_var.set(trace_id)
    return trace_id


def get_trace_id():
    return trace_id_var.get()


def get_logger(module: str, func: str):
    return logger.bind(
        trace_id=get_trace_id(),
        module=module,
        func=func
    )


def setup_logger():
    logger.remove()

    logger.add(
        sys.stdout,
        format=(
            "<green>{time:HH:mm:ss}</green> | "
            "<level>{level}</level> | "
            "trace=<cyan>{extra[trace_id]}</cyan> | "
            "<magenta>{extra[module]}</magenta>.<magenta>{extra[func]}</magenta> | "
            "{message}"
        ),
        level="DEBUG",
    )


setup_logger()