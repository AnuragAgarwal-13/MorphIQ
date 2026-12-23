"""Load bundled CSVs in one transaction. Never truncate or merge existing operations data."""
import csv
from contextlib import closing
from sqlalchemy import text
from app.core.database import engine
from data.snapshot import COUNTS, FOLDER


def seed_database():
    with engine.begin() as conn:
        pg = conn.dialect.name == "postgresql"
        if pg:
            conn.execute(text("LOCK TABLE support_engineers IN SHARE ROW EXCLUSIVE MODE"))
        else:
            conn.exec_driver_sql("BEGIN IMMEDIATE")
        counts = {name: conn.exec_driver_sql(f"SELECT COUNT(*) FROM {name}").scalar_one()
                  for name in COUNTS}
        if any(counts.values()):
            if not all(counts.values()):
                raise RuntimeError("Partial dataset found. No rows changed. Check the eight operations tables.")
            print(f"Keeping {sum(counts.values()):,} existing IT records.")
            return
        for name, expected in COUNTS.items():
            path = FOLDER / (name + ".csv")
            with path.open(encoding="utf-8", newline="") as f:
                reader = csv.reader(f)
                header = next(reader)
                actual = list(conn.exec_driver_sql(f"SELECT * FROM {name} LIMIT 0").keys())
                if actual != header:
                    raise ValueError(f"Unexpected CSV header for {name}")
                if pg:
                    with conn.connection.cursor() as cur:
                        with cur.copy(f"COPY {name} FROM STDIN WITH (FORMAT CSV, HEADER TRUE)") as copy:
                            copy.write(path.read_bytes())
                else:
                    placeholders = ", ".join("?" for _ in header)
                    with closing(conn.connection.cursor()) as cur:
                        cur.executemany(f"INSERT INTO {name} VALUES ({placeholders})",
                                        ([v or None for v in row] for row in reader))
            if conn.exec_driver_sql(f"SELECT COUNT(*) FROM {name}").scalar_one() != expected:
                raise ValueError(f"Unexpected row count in {name}.csv")
        conn.execute(text("INSERT INTO user_preferences (user_key) VALUES ('demo_user') ON CONFLICT DO NOTHING"))
    print(f"Loaded {sum(COUNTS.values()):,} synthetic IT operations records.")


if __name__ == "__main__":
    seed_database()
