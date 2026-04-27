from contextlib import asynccontextmanager
from contextvars import ContextVar
from typing import Optional

from api_referencia.services.apm.apm_interface import APMInterface

trace_id_ctx: ContextVar[Optional[str]] = ContextVar("trace_id", default=None)


# Utilize esse contexto do apm para caso seja uma aplicação procedural
@asynccontextmanager
async def apm_transaction(apm: APMInterface, name: str, type_: str = "custom"):
    try:
        apm.start_transaction(name, type_)
        yield
        apm.end_transaction(name, "success")
    except Exception as exc:
        apm.capture_exception(exc)
        apm.end_transaction(name, "error")
        raise
