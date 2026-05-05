from fastapi import HTTPException, status
from loguru import logger

from api_referencia.schemas.user_schema import (
    UserCreateRequest,
    UserResponse,
    UserUpdateRequest,
)
from api_referencia.services.apm.config import apm_service
from api_referencia.services.apm.decorator import trace_apm
from api_referencia.services.apm.span import trace_span
from dataclasses import asdict
from api_referencia.schemas.errors import UserNotFoundError, EmailAlreadyExistsError
from api_referencia.utils.security import get_password_hash


class UserModel:

    def __init__(self, db):
        self.db = db

    # GET - Listar usuários
    @trace_apm(apm_service, "user.get")
    async def get_users(
        self,
        limit: int = 100,
        offset: int = 0
    ) -> list[UserResponse]:

        return self.db.list_users(limit=limit, offset=offset)

    # GET - Buscar usuário por ID
    @trace_apm(apm_service, "user.get_by_id")
    async def get_user_by_id(
        self,
        id: int
    ) -> UserResponse:

        return self.db.get_user_by_id(id)

    # POST - Criar usuário
    @trace_apm(apm_service, "user.create_user")
    async def create_user(
        self,
        request: UserCreateRequest
    ) -> UserResponse:
        user_id = self.db.get_id()
        async with trace_span("check.email"):
            unique_email = self.db.get_user_by_email(request.email)

        if unique_email:
            logger.warning(
                "Tentativa de criação de usuário com email duplicado",
                extra={
                    "user_id": user_id,
                    "email": request.email
                }
            )

            raise EmailAlreadyExistsError(email=request.email)

        hashed_password = get_password_hash(request.password)

        async with trace_span("db.insert"):
            self.db.insert_user(
                [
                    user_id,
                    request.name,
                    request.email,
                    hashed_password
                ]
            )

        return {
            "id": user_id,
            "name": request.name,
            "email": request.email,
        }

    # PATCH - Atualizar usuário
    @trace_apm(apm_service, "user.update_user")
    async def patch_user(
        self,
        id: int,
        request: UserUpdateRequest
    ) -> UserResponse:

        async with trace_span("db.get_user"):
            user_exist = await self.get_user_by_id(id)

        if not user_exist:
            raise UserNotFoundError(user_id=id)

        # Converte dataclass em dict e remove campos não enviados (None)
        update_data = {k: v for k, v in asdict(request).items() if v is not None}

        # Se a senha for enviada para atualização, aplicar o hash
        if "password" in update_data:
            update_data["password"] = get_password_hash(update_data["password"])

        async with trace_span("db.update_user"):
            user = self.db.update_user(id, update_data)

        return user
