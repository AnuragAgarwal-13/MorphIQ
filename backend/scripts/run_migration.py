from pathlib import Path

from app.core.database import engine


BASE_DIR = Path(__file__).resolve().parents[1]

MIGRATION_FILE = (
    BASE_DIR / "migrations" / "001_initial_schema.sql"
)


def run_migration():
    sql = MIGRATION_FILE.read_text(encoding="utf-8")

    connection = engine.raw_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(sql)

        connection.commit()

        print("Migration executed successfully!")
        print("Database tables created.")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    run_migration()