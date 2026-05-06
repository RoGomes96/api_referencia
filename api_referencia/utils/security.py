from passlib.context import CryptContext

# Mudando para Argon2, que é mais seguro e resolve os bugs de compatibilidade
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica se a senha em texto plano coincide com o hash."""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Gera um hash Argon2 da senha."""
    return pwd_context.hash(password)
