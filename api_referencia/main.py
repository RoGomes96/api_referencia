from api_referencia.utils import apm, elasticapm
from elasticapm.contrib.starlette import ElasticAPM
from fastapi import FastAPI
from starlette.middleware.gzip import GZipMiddleware

from  import routes
from api_referencia.utils.openapi_detail import detail
from .utils import ORJSONResponse

elasticapm.instrument()

app = FastAPI(
    title=detail.title,
    summary=detail.summary,
    description=detail.description,
    version=detail.version,
    terms_of_service=detail.terms_of_service,
    contact=detail.contact,
    license_info=detail.license_info,
    default_response_class=ORJSONResponse,
)

app.include_router(routes.router)
app.add_middleware(ElasticAPM, client=apm)
app.add_middleware(
    GZipMiddleware,
    # Define o tamanho mínimo (em bytes) da resposta para que a compressão seja aplicada.
    minimum_size=5 * 1024 * 1024,  # 5242880 Define o limite de 5 MB em bytes
)
