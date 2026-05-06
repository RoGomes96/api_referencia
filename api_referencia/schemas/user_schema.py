from typing import Annotated

from pydantic import ConfigDict, EmailStr, Field
from pydantic.dataclasses import dataclass

# Configuração global para as dataclasses
CONFIG = ConfigDict(
    from_attributes=True,  # Permite criar a partir de objetos/dicionários (antigo orm_mode)
    validate_assignment=True,
    arbitrary_types_allowed=True,
)


@dataclass(config=CONFIG)
class UserCreateRequest:
    name: Annotated[
        str, Field(description="Nome do usuário", examples=["Usuário Teste"])
    ]
    email: Annotated[
        EmailStr,
        Field(
            description="E-mail único do usuário",
            examples=["usuario@example.com"],
        ),
    ]
    password: Annotated[
        str, Field(description="Senha de acesso", examples=["senha123"])
    ]


@dataclass(config=CONFIG)
class UserUpdateRequest:
    name: Annotated[
        str | None,
        Field(
            description="Nome do usuário",
            default=None,
            examples=["Usuário Teste Atualizado"],
        ),
    ]
    email: Annotated[
        EmailStr | None,
        Field(
            description="E-mail do usuário",
            default=None,
            examples=["usuario@example.com"],
        ),
    ]
    password: Annotated[
        str | None,
        Field(description="Nova senha", default=None, examples=["nova_senha"]),
    ]


@dataclass(config=CONFIG)
class UserResponse:
    id: Annotated[
        int, Field(description="ID identificador do usuário", examples=[1])
    ]
    name: Annotated[
        str, Field(description="Nome completo", examples=["Usuário Teste"])
    ]
    email: Annotated[
        EmailStr,
        Field(description="E-mail cadastrado", examples=["usuario@example.com"]),
    ]
