from sqlalchemy import create_engine, event, text, URL
from sqlalchemy.orm import sessionmaker

from app.core.config import settings


def make_engine():
    if settings.DB_MODE == "sqlite":
        path = settings.SQLITE_FILE.resolve()
        path.parent.mkdir(exist_ok=True, parents=True)
        db = create_engine(URL.create("sqlite", database=str(path)),
                           connect_args={"check_same_thread": False, "timeout": 10})

        @event.listens_for(db, "connect")
        def foreign_keys(connection, _):
            connection.execute("PRAGMA foreign_keys = ON")

        return db

    url = URL.create("postgresql+psycopg", username=settings.DB_USER,
                     password=settings.DB_PASSWORD.get_secret_value(),
                     host=settings.DB_HOST, port=settings.DB_PORT, database=settings.DB_NAME)
    return create_engine(url, pool_pre_ping=True, connect_args={"connect_timeout": 6, "options": "-c timezone=Asia/Kolkata"})


engine = make_engine()
SessionLocal = sessionmaker(bind=engine, autoflush=False)


def get_db():
    with SessionLocal() as session:
        yield session


def test_connection():
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
        print(f"Connected to {engine.dialect.name}.")


if __name__ == "__main__":
    test_connection()
