from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request


class APMMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        apm_service = getattr(request.app.state, "apm_service", None)

        if not apm_service:
            return await call_next(request)

        transaction_name = f"{request.method} {request.url.path}"

        try:
            apm_service.start_transaction(transaction_name)

            response = await call_next(request)

            apm_service.end_transaction(transaction_name, "success")


        except Exception as exc:
            apm_service.capture_exception(exc)
            apm_service.end_transaction(transaction_name, "error")
            raise

        else:
            return response
