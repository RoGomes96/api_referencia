import sys

from loguru import logger

from api_referencia.services.apm.context import trace_id_ctx


def setup_logger():
    logger.remove()

    logger.add(
        sys.stdout,
        level="INFO",
        format="{time} | {level} | {message}",
        backtrace=True,
        diagnose=True,
    )

    return logger


def inject_trace_id(record):
    record["extra"]["trace_id"] = trace_id_ctx.get()


logger = logger.patch(inject_trace_id)
