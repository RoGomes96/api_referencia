# observability/apm/middleware.py

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from api_referencia.services.apm.config import apm_service


class APMMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request: Request, call_next):

        if not apm_service:
            return await call_next(request)

        transaction_name = f"{request.method} {request.url.path}"

        try:
            apm_service.start_transaction(transaction_name)

            response = await call_next(request)

            apm_service.end_transaction(transaction_name, "success")

            return response

        except Exception as exc:
            apm_service.capture_exception(exc)
            apm_service.end_transaction(transaction_name, "error")
            raise
