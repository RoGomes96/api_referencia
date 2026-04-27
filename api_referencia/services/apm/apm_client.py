# observability/apm/elastic_apm.py

import elasticapm

from api_referencia.services.apm.apm_interface import APMInterface
from api_referencia.services.apm.context import trace_id_ctx


class APMElastic(APMInterface):

    def __init__(self, client: elasticapm.Client):
        self._client = client

    def start_transaction(self, name: str, type_: str = "request") -> None:
        self._client.begin_transaction(type_)
        elasticapm.set_transaction_name(name)

        trace_id = elasticapm.get_trace_id() or "unknown"
        trace_id_ctx.set(trace_id)

    def end_transaction(self, name: str, result: str = "success") -> None:
        self._client.end_transaction(name, result)

    def capture_exception(self, exc: Exception) -> None:
        self._client.capture_exception()

    def capture_message(self, message: str, extra=None) -> None:
        self._client.capture_message(message, custom=extra or {})

    def set_context(self, context, key="custom") -> None:
        elasticapm.set_custom_context(context)
