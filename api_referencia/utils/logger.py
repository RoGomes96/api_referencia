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
        diagnose=True
    )

    logger.add(
        "logs/app.log",
        rotation="10 MB",
        retention="10 days",
        level="INFO"
    )

    return logger

def inject_trace_id(record):
    record["extra"]["trace_id"] = trace_id_ctx.get()


logger = logger.patch(inject_trace_id)

logger.add(
    "app.log",
    format="{time} | {level} | trace_id={extra[trace_id]} | {message}",
    level="INFO",
)
