from pydantic import BaseModel


class UserCreateRequest(BaseModel):
    name: str
    email: str
    password: str


class UserUpdateRequest(BaseModel):
    name: str | None
    email: str | None
    password: str | None


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
