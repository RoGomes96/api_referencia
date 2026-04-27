import inspect
from collections.abc import Callable
from functools import wraps

from api_referencia.services.apm.apm_interface import APMInterface
from api_referencia.services.apm.context import apm_transaction, trace_id_ctx
from api_referencia.services.apm.context_sync import apm_transaction_sync


def trace_apm(apm: APMInterface, name: str):

    def decorator(func: Callable):
        if apm is None:
            return func

        if inspect.iscoroutinefunction(func):

            @wraps(func)
            async def async_wrapper(*args, **kwargs):
                if trace_id_ctx.get():
                    return await func(*args, **kwargs)
                async with apm_transaction(apm, name):
                    return await func(*args, **kwargs)

            return async_wrapper

        else:

            @wraps(func)
            def sync_wrapper(*args, **kwargs):
                if trace_id_ctx.get():
                    return func(*args, **kwargs)
                with apm_transaction_sync(apm, name):
                    return func(*args, **kwargs)

            return sync_wrapper

    return decorator
