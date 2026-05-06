from typing import Any

from loguru import logger
from pydantic import TypeAdapter

_ADAPTER_CACHE: dict[Any, TypeAdapter] = {}


def get_cached_adapter(schema: type, is_list: bool) -> TypeAdapter:
    """Busca ou cria um adaptador pydantic em cache."""
    cache_key = (schema, is_list)
    if cache_key not in _ADAPTER_CACHE:
        if is_list:
            _ADAPTER_CACHE[cache_key] = TypeAdapter(list[schema])
        else:
            _ADAPTER_CACHE[cache_key] = TypeAdapter(schema)
    return _ADAPTER_CACHE[cache_key]


async def return_adapter(raw_data: Any, schema: type, cached: bool = False):
    """
    Converte dados brutos (do Banco ou Cache) para o Schema Pydantic.
    """
    if not schema or raw_data is None:
        return raw_data

    try:
        # 1. Identifica se é uma lista ou objeto único
        is_list = isinstance(raw_data, (list, tuple))
        adapter = get_cached_adapter(schema, is_list)

        # 2. Se vier do cache, o dado já é um dicionário/lista (JSON puro)
        if cached:
            return adapter.validate_python(raw_data)

        # 3. Se vier do banco (Cache Miss):
        # Muitas vezes o banco retorna objetos 'Row' que não são dicionários puros.
        # O 'from_attributes=True' permite que o Pydantic leia atributos de objetos (como o Oracle/SQLAlchemy)
        return adapter.validate_python(raw_data, from_attributes=True)

    except Exception as e:
        logger.error(
            f"[ADAPTER] Erro ao validar dados com {schema.__name__}: {e}"
        )
        # Em caso de erro crítico de validação, retornamos o dado bruto para não quebrar a API,
        # mas o ideal é tratar o erro.
        return raw_data
