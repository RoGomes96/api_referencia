from typing import list

from fastapi import APIRouter, Depends, status

from api_referencia.controllers.user_controller import UserController
from api_referencia.schemas.user_schema import (
    UserCreateRequest,
    UserResponse,
    UserUpdateRequest,
)

router = APIRouter(prefix="/users", tags=["Users"])


# GET - Listar usuários
@router.get(
    "/listar",
    response_model=list[UserResponse]
)
def list_users(
    controller: UserController = Depends(get_user_controller)
):
    return controller.list_users()


# GET - Buscar usuário por ID
@router.get(
    "/find/{user_id}",
    response_model=UserResponse
)
def get_user(
    user_id: int,
    controller: UserController = Depends(get_user_controller)
):
    return controller.get_user(user_id)


# POST - Criar usuário
@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def create_user(
    request: UserCreateRequest,
    controller: UserController = Depends(get_user_controller)
):
    return controller.create_user(request)


# PATCH - Atualizar usuário parcialmente
@router.patch(
    "/{user_id}",
    response_model=UserResponse
)
def update_user(
    user_id: int,
    request: UserUpdateRequest,
    controller: UserController = Depends(get_user_controller)
):
    return controller.update_user(user_id, request)