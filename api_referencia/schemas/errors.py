class UserNotFoundError(Exception):
    def __init__(self, user_id: int | str | None = None):
        self.user_id = user_id
        if user_id:
            self.message = (
                f"Usuário com identificador '{user_id}' não foi encontrado."
            )
        else:
            self.message = "Usuário não encontrado."
        super().__init__(self.message)


class EmailAlreadyExistsError(Exception):
    def __init__(self, email: str | None = None):
        self.email = email
        if email:
            self.message = (
                f"O e-mail '{email}' já está em uso por outro usuário."
            )
        else:
            self.message = "O e-mail informado já existe."
        super().__init__(self.message)


class GenericInternalError(Exception):
    def __init__(self, details: str = "Ocorreu um erro interno."):
        self.message = details
        super().__init__(self.message)
