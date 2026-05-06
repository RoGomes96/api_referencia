import functools
import hashlib
from datetime import datetime, time
from typing import Any, Protocol, runtime_checkable

from loguru import logger

from api_referencia.services import return_adapter


@runtime_checkable
class CacheBackend(Protocol):
    """Contrato estrutural para qualquer engine de cache."""

    async def get(self, key: str) -> Any | None:
        """Retorna o valor cacheado ou None se ausente/expirado."""
        ...

    async def set(
        self,
        key: str,
        value: Any,
        ttl_seconds: int | None = None,
        reset_at: time | None = None,
    ) -> None:
        """Armazena o valor com a política de expiração informada."""
        ...

    async def close(self) -> None: ...


def generate_key(func, args, kwargs):
    # Filtra kwargs: remove o objeto 'request'
    filtered_kwargs = {k: v for k, v in kwargs.items() if k != "request"}

    # Filtra args: remove o objeto Request
    filtered_args = [arg for arg in args if type(arg).__name__ != "Request"]

    # Query params do request
    request = kwargs.get("request")
    query_data = sorted(request.query_params.items()) if request else []

    # Monta o payload com os argumentos filtrados e ordenados
    payload = f"{filtered_args}:{sorted(filtered_kwargs.items())}:{query_data}".encode()
    return (
        f"{func.__name__}:{hashlib.blake2b(payload, digest_size=16).hexdigest()}"
    )


from api_referencia.services.config import settings


def async_cache(
    ttl_seconds: int = None, reset_at: time = None, schema: Any = None
):
    """
    Decorador Cache-aside assíncrono com suporte a toggle via .env.
    """

    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            # Se o cache estiver desabilitado nas configurações, ignora e chama a função original
            if not settings.CACHE_ENABLED:
                return await func(*args, **kwargs)

            key = generate_key(func, args=args, kwargs=kwargs)

            # Recupera o backend configurado no app.state.cache
            current_backend = kwargs.get("request").app.state.cache

            # Tenta buscar no Cache
            try:
                cached_val = await current_backend.get(key)
                if cached_val:
                    logger.info(f"[CACHE] chave encontrada: {key}")
                    return await return_adapter(cached_val, schema, cached=True)
                logger.info(f"[CACHE] chave não encontrada: {key}")
            except Exception as e:
                logger.warning(
                    f"[CACHE] Falha ao ler do cache (fallback para banco): {str(e)}"
                )

            # Executa a função original (busca no banco)
            result = await func(*args, **kwargs)

            # Adapta o resultado para o Schema Pydantic
            adapted_result = await return_adapter(result, schema, cached=False)

            # Prepara o dado para salvar no Redis (converte modelos Pydantic em dict/list)
            serializable_result = adapted_result
            if hasattr(adapted_result, "model_dump"):
                serializable_result = adapted_result.model_dump()
            elif isinstance(adapted_result, list):
                serializable_result = [
                    item.model_dump() if hasattr(item, "model_dump") else item
                    for item in adapted_result
                ]

            # Salva no Redis
            try:
                await current_backend.set(
                    key,
                    serializable_result,
                    ttl_seconds=ttl_seconds,
                    reset_at=reset_at,
                )
                logger.debug(f"[CACHE] Dado inserido no cache: {key}")
            except Exception as e:
                logger.warning(f"[CACHE] Falha ao salvar no cache: {str(e)}")

            return adapted_result

        return wrapper

    return decorator
