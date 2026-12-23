"""Idempotent schema setup for the selected database. No tables are dropped."""
from app.core.config import BASE_DIR
from app.core.database import engine


def run_migration():
    folder = BASE_DIR / "migrations"
    sqlite = engine.dialect.name == "sqlite"
    files = [folder / "demo_sqlite.sql"] if sqlite else sorted(folder.glob("[0-9]*.sql"))
    connection = engine.raw_connection()
    try:
        cursor = connection.cursor()
        try:
            for path in files:
                sql = path.read_text(encoding="utf-8")
                if sqlite:
                    cursor.executescript(sql)
                else:
                    cursor.execute(sql)
                print(f"Applied {path.name}")
            connection.commit()
        finally:
            cursor.close()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


if __name__ == "__main__":
    run_migration()
