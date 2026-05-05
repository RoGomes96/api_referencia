
from api_referencia.services.cache import async_cache
from fastapi import APIRouter, Query, Request, status

from api_referencia.schemas.user_schema import (
    UserCreateRequest,
    UserResponse,
    UserUpdateRequest,
)
from api_referencia.schemas.errors import UserNotFoundError, GenericInternalError

router = APIRouter(prefix="/users", tags=["Users"])


# GET - Listar usuários
@router.get(
    "/",
    response_model=list[UserResponse],
)
@async_cache(ttl_seconds=3600, schema=UserResponse)
async def list_users(
    request: Request,
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    model = request.app.state.model
    users = await model.get_users(limit=limit, offset=offset)
    return [UserResponse(**user) for user in users]


# GET - Buscar usuário por ID
@router.get(
    "/{id}",
    response_model=UserResponse
)
@async_cache(ttl_seconds=3600, schema=UserResponse)
async def get_user_id(
    request: Request,
    id: int,
):
    model = request.app.state.model
    user = await model.get_user_by_id(id)
    if not user:
        raise UserNotFoundError(user_id=id)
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
    "/{id}",
    response_model=UserResponse
)
async def update_user(
    request: Request,
    id: int,
    payload: UserUpdateRequest,
):
    model = request.app.state.model
    user = await model.patch_user(id, payload)
    return UserResponse(**user)
