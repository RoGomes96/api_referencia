from pathlib import Path

import duckdb

from api_referencia.schemas.errors import GenericInternalError
from api_referencia.templates import get_jinjasql_engine
from api_referencia.utils.logger import logger
from api_referencia.utils.retries import standard_retry


class DuckDbDatabase:
    def __init__(self):
        self.jinja_env = get_jinjasql_engine()

    def _render_sql(self, template_name: str, **kwargs) -> str:
        """Busca e renderiza um template da pasta queries."""
        return self.jinja_env.get_template(
            f"queries/{template_name}.sql.j2"
        ).render(**kwargs)

    def get_connection(self):
        db_path = Path(__file__).parent / "database.duckdb"
        return duckdb.connect(str(db_path))

    @standard_retry
    def list_users(self, limit: int = 100, offset: int = 0):
        try:
            query = self._render_sql("users", limit=limit, offset=offset)
            with self.get_connection() as conn:
                result = conn.execute(query)
                columns = [col[0] for col in result.description]
                rows = result.fetchall()
                df = [dict(zip(columns, row)) for row in rows]
        except Exception as e:
            raise GenericInternalError(
                details=f"Falha de banco de dados ao buscar usuários via Jinja2: {str(e)}"
            ) from e
        else:
            return df

    @standard_retry
    def get_user_by_id(self, user_id: int):
        try:
            query = self._render_sql("user_by_id")
            with self.get_connection() as conn:
                result = conn.execute(query, [user_id])
                row = result.fetchone()
                if not row:
                    return None

                columns = [col[0] for col in result.description]

                return dict(zip(columns, row))

        except Exception as e:
            logger.error(f"Erro ao buscar usuário: {str(e)}")
            return None

    @standard_retry
    def insert_user(self, parameters):
        try:
            query = self._render_sql("insert_user")
            with self.get_connection() as conn:
                conn.execute(query, parameters)
        except Exception as e:
            logger.error("Erro ao inserir usuário")
            raise GenericInternalError(
                details=f"Falha de banco de dados ao inserir usuário: {str(e)}"
            ) from e

    @standard_retry
    def get_id(self):
        query = self._render_sql("get_id")
        with self.get_connection() as conn:
            ultimo_id = conn.execute(query).fetchone()[0]
        return int(ultimo_id) + 1

    def get_user_by_email(self, email: str):
        query = self._render_sql("get_user_by_email")
        with self.get_connection() as conn:
            result = conn.execute(query, [email])
            row = result.fetchone()
            if not row:
                return None

            columns = [col[0] for col in result.description]

        return dict(zip(columns, row))

    @standard_retry
    def update_user(self, user_id: int, data: dict):
        try:
            fields = list(data.keys())
            values = list(data.values())
            values.append(user_id)
            # Renderiza a query passando a lista de campos
            query = self._render_sql("update_user", fields=fields)
            with self.get_connection() as conn:
                conn.execute(query, values)
            return self.get_user_by_id(user_id)

        except Exception as e:
            logger.error(f"Erro ao atualizar usuário {user_id}: {str(e)}")
            raise GenericInternalError(
                details=f"Falha ao atualizar usuário: {str(e)}"
            ) from e
