
from fastapi import APIRouter, Query, Request, status

from api_referencia.schemas.user_schema import (
    UserCreateRequest,
    UserResponse,
    UserUpdateRequest,
)

router = APIRouter(prefix="/users", tags=["Users"])


# GET - Listar usuários
@router.get(
    "/users",
    response_model=list[UserResponse],
)
async def list_users(
    request: Request,
):
    model = request.app.state.model
    users = await model.get_users()
    return [UserResponse(**user) for user in users]


# GET - Buscar usuário por ID
@router.get(
    "/users/{id}",
    response_model=UserResponse
)
async def get_user_id(
    request: Request,
    user_id: int = Query(
        ..., description="Id do usuário a ser buscado no banco."
    ),
):
    model = request.app.state.model
    user = await model.get_user_by_id(user_id, request.name)
    return UserResponse(**user)


# POST - Criar usuário
@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
async def put_user(
    request: Request,
    payload: UserCreateRequest
):
    model = request.app.state.model
    user = await model.create_user(payload)
    return user


# PATCH - Atualizar usuário parcialmente
@router.patch(
    "/{user_id}",
    response_model=UserResponse
)
async def update_user(
    user_id: int,
    request: UserUpdateRequest,
):
    model = request.app.state.model
    user = await model.patch_user()
    return UserResponse(**user)
