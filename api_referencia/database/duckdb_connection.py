from pathlib import Path

import duckdb


class DuckDbDatabase:
    def get_connection(self):
        db_path = Path(__file__).parent / "database.duckdb"
        return duckdb.connect(str(db_path))

    def list_users(self):
        with self.get_connection() as conn:
            result = conn.execute("SELECT * FROM users")
            columns = [col[0] for col in result.description]
            rows = result.fetchall()
            df = [dict(zip(columns, row)) for row in rows]
            print(df)
        return df

    def get_user_by_id(self, parameters):
        with self.get_connection() as conn:
            result = conn.execute(
                """
                SELECT * FROM users
                WHERE user_id = ?
                """,
                parameters
            )
            row = result.fetchone()
            if not row:
                return None

            columns = [col[0] for col in result.description]

        return dict(zip(columns, row))

    def insert_user(self, parameters):
        with self.get_connection() as conn:
            conn.execute(
                """
                INSERT INTO users (id, name, email, password)
                VALUES (?,?, ?, ?)
                """,
                parameters
            )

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

        self.execute(query, values)

        return self.get_user_by_id(user_id)
