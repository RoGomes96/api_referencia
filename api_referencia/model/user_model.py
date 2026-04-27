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


class UserModel:

    def __init__(self, db):
        self.db = db

    # GET - Listar usuários
    @trace_apm(apm_service, "user.get")
    async def get_users(
        self
    ) -> list[UserResponse]:

        return self.db.list_users()

    # GET - Buscar usuário por ID
    @trace_apm(apm_service, "user.get_by_id")
    async def get_user_by_id(
        self,
        id: int
    ) -> UserResponse:
        parameters = [id]

        return self.db.get_user_by_id(parameters)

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

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email já está em uso por outro usuário"
            )

        async with trace_span("db.insert"):
            self.db.insert_user(
                [
                    user_id,
                    request.name,
                    request.email,
                    request.password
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
        user_id: int,
        request: UserUpdateRequest
    ) -> UserResponse:

        async with trace_span("db.get_user"):
            user_exist = await self.list_user_by_id(user_id)

        if not user_exist:
            raise HTTPException(
                status_code=404,
                detail="Usuário não encontrado"
            )

        update_data = request.model_dump(exclude_unset=True)

        async with trace_span("db.update_user"):
            user = self.db.update_user(user_id, update_data)

        return user
