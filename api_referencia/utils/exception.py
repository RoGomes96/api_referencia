import logging

from fastapi import FastAPI, Request, HTTPException
from fastapi.exceptions import RequestValidationError

from api_referencia.schemas.errors import (
    EmailAlreadyExistsError,
    GenericInternalError,
    UserNotFoundError,
)
from api_referencia.services.apm.config import apm_service
from api_referencia.utils import ORJSONResponse
from api_referencia.utils.logger import setup_logger

logger = setup_logger()

def register_exception_handlers(app: FastAPI):
    # Handler para Erro de Validação (Pydantic/FastAPI)
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        logger.warning(f"Erro de validação: {exc.errors()}")
        return ORJSONResponse(
            status_code=422,
            content={
                "detail": "Erro de validação nos dados enviados.",
                "errors": exc.errors()
            }
        )

    # Handler para HTTPException (Erros disparados pelo FastAPI como 404, 405, etc)
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        logger.warning(f"HTTP Error {exc.status_code}: {exc.detail}")
        return ORJSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail}
        )

    # Handlers Customizados do Negócio
    @app.exception_handler(UserNotFoundError)
    async def user_not_found_handler(request: Request, exc: UserNotFoundError):
        logger.warning(f"Erro 404: {exc.message}")
        return ORJSONResponse(
            status_code=404,
            content={"detail": exc.message}
        )

    @app.exception_handler(EmailAlreadyExistsError)
    async def email_exists_handler(request: Request, exc: EmailAlreadyExistsError):
        logger.warning(f"Erro 409: {exc.message}")
        return ORJSONResponse(
            status_code=409,
            content={"detail": exc.message}
        )

    # Handler Genérico para Erros Internos Conhecidos (GenericInternalError)
    @app.exception_handler(GenericInternalError)
    async def generic_internal_handler(request: Request, exc: GenericInternalError):
        logger.error(f"Erro interno controlado: {exc.message}", exc_info=True)
        if apm_service:
            apm_service.capture_exception(exc)
        return ORJSONResponse(
            status_code=500,
            content={"detail": exc.message}
        )

    # Handler GLOBAL para QUALQUER exceção não tratada
    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        logger.error(f"Erro inesperado: {str(exc)}", exc_info=True)
        
        if apm_service:
            apm_service.capture_exception(exc)

        return ORJSONResponse(
            status_code=500,
            content={"detail": "Ocorreu um erro interno inesperado no servidor."}
        )
