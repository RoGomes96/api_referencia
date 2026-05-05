import uvicorn
import os
from contextlib import asynccontextmanager
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from starlette.middleware.gzip import GZipMiddleware
from api_referencia.services.cache.backend.redis import RedisCacheBackend

from api_referencia.database.duckdb_connection import DuckDbDatabase
from api_referencia.model.user_model import UserModel
from api_referencia.routes import router
from api_referencia.services.apm.middleware import APMMiddleware
from api_referencia.utils import ORJSONResponse
from api_referencia.utils.logger import setup_logger
from api_referencia.utils.openapi_detail import detail
from api_referencia.utils.exception import register_exception_handlers

from api_referencia.services.apm.config import apm_service

logger = setup_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Inicialização do Banco de Dados
    app.state.model = UserModel(DuckDbDatabase())

    # Inicialização do APM controlada pelo Lifespan
    app.state.apm_service = apm_service
    # Inicialização do Cache Redis (Configurações do .env)
    redis_host = os.getenv("REDIS_HOST", "localhost")
    redis_port = int(os.getenv("REDIS_PORT", 6379))
    redis_db = int(os.getenv("REDIS_DB", 0))

    logger.info(f"Conectando ao Redis em {redis_host}:{redis_port} (DB: {redis_db})")
    app.state.cache = RedisCacheBackend(host=redis_host, port=redis_port, db=redis_db)
    
    try:
        await app.state.cache._client.ping()
        logger.info("Conexão com Redis estabelecida")
    except Exception as e:
        logger.error(f"Não foi possível conectar ao Redis: {e}. O cache será ignorado.")

    logger.info("Aplicação iniciada com sucesso")
    yield
    await app.state.cache.close()
    logger.info("Aplicação encerrada")


app = FastAPI(
    lifespan=lifespan,
    title=detail.title,
    summary=detail.summary,
    description=detail.description,
    version=detail.version,
    terms_of_service=detail.terms_of_service,
    contact=detail.contact,
    license_info=detail.license_info,
    default_response_class=ORJSONResponse,
)
register_exception_handlers(app)

app.include_router(router.router)
app.add_middleware(APMMiddleware)
app.add_middleware(
    GZipMiddleware,
    # Define o tamanho mínimo (em bytes) da resposta para que a compressão seja aplicada.
    minimum_size=5 * 1024 * 1024,  # 5242880 Define o limite de 5 MB em bytes
)
