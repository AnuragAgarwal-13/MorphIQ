from sqlalchemy import text

from app.core.database import engine


def inspect_schema():

    query = text("""
        SELECT
            table_name,
            column_name,
            data_type,
            is_nullable
        FROM information_schema.columns
        WHERE table_schema = 'public'
        ORDER BY table_name, ordinal_position;
    """)

    with engine.connect() as connection:

        rows = connection.execute(query).mappings().all()

        current_table = None

        for row in rows:

            if current_table != row["table_name"]:

                current_table = row["table_name"]

                print("\n" + "=" * 60)
                print(f"TABLE: {current_table}")
                print("=" * 60)

            print(
                f"{row['column_name']:25}"
                f"{row['data_type']:30}"
                f"Nullable: {row['is_nullable']}"
            )


if __name__ == "__main__":
    inspect_schema()