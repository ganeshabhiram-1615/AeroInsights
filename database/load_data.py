
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from config import CLEAN_FILE, DATABASE_MODE
from database.db import connect


CREATE_SQLITE = """
CREATE TABLE IF NOT EXISTS flights (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    airline TEXT,
    flight_number INTEGER,
    origin_airport TEXT,
    destination_airport TEXT,
    departure_delay REAL,
    arrival_delay REAL,
    cancelled INTEGER,
    diverted INTEGER,
    month INTEGER,
    day INTEGER,
    day_of_week INTEGER,
    carrier_delay REAL,
    weather_delay REAL,
    nas_delay REAL,
    security_delay REAL,
    late_aircraft_delay REAL,
    arrival_delay_outlier INTEGER,
    delay_status TEXT,
    route TEXT
)
"""

CREATE_PG = CREATE_SQLITE.replace(
    "id INTEGER PRIMARY KEY AUTOINCREMENT",
    "id BIGSERIAL PRIMARY KEY"
)


def main():
    if not CLEAN_FILE.exists():
        raise FileNotFoundError(
            "Cleaned CSV not found. Run preprocessing first."
        )

    df = pd.read_csv(CLEAN_FILE)

    columns = [
        "airline", "flight_number", "origin_airport",
        "destination_airport", "departure_delay",
        "arrival_delay", "cancelled", "diverted",
        "month", "day", "day_of_week",
        "carrier_delay", "weather_delay", "nas_delay",
        "security_delay", "late_aircraft_delay",
        "arrival_delay_outlier", "delay_status", "route"
    ]

    for col in columns:
        if col not in df.columns:
            df[col] = None

    df = df[columns]

    # Convert missing values to SQL NULL and NumPy values to Python values.
    rows = []
    for row in df.itertuples(index=False, name=None):
        clean_row = []
        for value in row:
            if pd.isna(value):
                clean_row.append(None)
            elif hasattr(value, "item"):
                clean_row.append(value.item())
            else:
                clean_row.append(value)
        rows.append(tuple(clean_row))

    conn = connect()

    try:
        cur = conn.cursor()

        create_sql = CREATE_PG if DATABASE_MODE == "postgres" else CREATE_SQLITE
        cur.execute(create_sql)

        # Replace existing flight records on each complete reload.
        if DATABASE_MODE == "postgres":
            cur.execute("TRUNCATE TABLE flights RESTART IDENTITY")
        else:
            cur.execute("DELETE FROM flights")

        placeholder = "%s" if DATABASE_MODE == "postgres" else "?"
        marks = ",".join([placeholder] * len(columns))

        sql = f"""
        INSERT INTO flights ({','.join(columns)})
        VALUES ({marks})
        """

        batch_size = 1000

        for start in range(0, len(rows), batch_size):
            batch_rows = rows[start:start + batch_size]
            cur.executemany(sql, batch_rows)

            print(
                f"Uploaded {min(start + batch_size, len(rows)):,}"
                f"/{len(rows):,}"
            )

        conn.commit()
        cur.close()

        print(
            f"\nSUCCESS: Loaded {len(rows):,} records "
            f"into {DATABASE_MODE} database."
        )

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    main()
