from pathlib import Path
from api_referencia.utils.logger import logger
from api_referencia.utils.retries import standard_retry
import duckdb

from api_referencia.schemas.errors import GenericInternalError


class DuckDbDatabase:
    def get_connection(self):
        db_path = Path(__file__).parent / "database.duckdb"
        return duckdb.connect(str(db_path))


    @standard_retry
    def list_users(self, limit: int = 100, offset: int = 0):
        try:
            with self.get_connection() as conn:
                result = conn.execute(
                    "SELECT * FROM users LIMIT ? OFFSET ?",
                    [limit, offset]
                )
                columns = [col[0] for col in result.description]
                rows = result.fetchall()
                df = [dict(zip(columns, row)) for row in rows]
            return df
        except Exception as e:
            raise GenericInternalError(details=f"Falha de banco de dados ao buscar usuários: {str(e)}")

    @standard_retry
    def get_user_by_id(self, parameters):
        try:
            with self.get_connection() as conn:
                result = conn.execute(
                    """
                    SELECT * FROM users
                    WHERE id = ?
                    """,
                    parameters
                )
                row = result.fetchone()
                if not row:
                    return None

                columns = [col[0] for col in result.description]

                return dict(zip(columns, row))

        except Exception as e:
            logger.error(f"Usuário não encontrado")
            return None

    @standard_retry
    def insert_user(self, parameters):
        try:
            with self.get_connection() as conn:
                conn.execute(
                    """
                    INSERT INTO users (id, name, email, password)
                    VALUES (?,?, ?, ?)
                    """,
                    parameters
                )
        except Exception as e:
            logger.error(f"Erro ao inserir usuário")
            raise GenericInternalError(details=f"Falha de banco de dados ao inserir usuário: {str(e)}")

    @standard_retry
    def get_id(self):
        with self.get_connection() as conn:
            ultimo_id = conn.execute(
                "SELECT COALESCE(MAX(id), 0) FROM users"
            ).fetchone()[0]
        return int(ultimo_id) + 1

    def get_user_by_email(
        self,
        email: str
    ):

        with self.get_connection() as conn:
            result = conn.execute(
                """
                    SELECT * FROM users
                    WHERE email = ?
                """,
                [email]
            )
            row = result.fetchone()
            if not row:
                return None

            columns = [col[0] for col in result.description]

        return dict(zip(columns, row))

    @standard_retry
    def update_user(self, user_id: int, data: dict):
        fields = []
        values = []

        for key, value in data.items():
            fields.append(f"{key} = ?")
            values.append(value)

        query = f"""
            UPDATE users
            SET {', '.join(fields)}
            WHERE id = ?
        """

        values.append(user_id)
        with self.get_connection() as conn:
            conn.execute(query, values)

        return self.get_user_by_id([user_id])
