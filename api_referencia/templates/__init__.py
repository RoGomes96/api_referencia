from jinja2 import Environment
from jinja2.loaders import PackageLoader


def get_jinjasql_engine() -> Environment:
    """
    Cria e retorna o objeto jinja2.Environment configurado para carregar templates do diretório 'templates'.
    """
    if not hasattr(get_jinjasql_engine, "_env"):
        loader = PackageLoader("api_referencia", "templates")
        get_jinjasql_engine._env = Environment(loader=loader, autoescape=True)
    return get_jinjasql_engine._env
