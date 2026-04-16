from dataclasses import dataclass
from importlib.metadata import version


@dataclass
class DetailAPI:
    title: str
    summary: str | None
    description: str
    version: str
    terms_of_service: str | None
    contact: dict | None
    license_info: dict | None


description = """
Application Programming Interface desenvolvida para uso de referência de estrutura para API REST.

Esta API fornece uma interface documentada para explicação da estrutura e o que deve conter em uma API REST.
"""

detail = DetailAPI(
    title="Referência para API REST",
    summary=None,
    description=description,
    version=version("api-referencia"),
    terms_of_service=None,
    contact={
        "name": "Suport Infra TI Transpetro",
        "email": "infrati@transpetro.com.br",
    },
    license_info=None,
)
