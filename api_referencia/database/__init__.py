from api_referencia.database.duckdb_connection import DuckDbDatabase


def init_db():
    conn = DuckDbDatabase().get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    conn.close()


if __name__ == "__main__":
    init_db()
