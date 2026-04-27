from contextlib import contextmanager

from api_referencia.services.apm.apm_interface import APMInterface


# Utilize esse contexto do apm para caso seja uma aplicação async
@contextmanager
def apm_transaction_sync(apm: APMInterface, name: str, type_: str = "custom"):
    try:
        apm.start_transaction(name, type_)
        yield
        apm.end_transaction(name, "success")
    except Exception as exc:
        apm.capture_exception(exc)
        apm.end_transaction(name, "error")
        raise
