import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
import pandas as pd
from config import CLEAN_FILE, DATABASE_MODE
from database.db import connect

CREATE_SQLITE = '''
CREATE TABLE IF NOT EXISTS flights (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 airline TEXT, flight_number INTEGER, origin_airport TEXT, destination_airport TEXT,
 departure_delay REAL, arrival_delay REAL, cancelled INTEGER, diverted INTEGER,
 month INTEGER, day INTEGER, day_of_week INTEGER, carrier_delay REAL,
 weather_delay REAL, nas_delay REAL, security_delay REAL, late_aircraft_delay REAL,
 arrival_delay_outlier INTEGER, delay_status TEXT, route TEXT
)'''
CREATE_PG = CREATE_SQLITE.replace("id INTEGER PRIMARY KEY AUTOINCREMENT", "id BIGSERIAL PRIMARY KEY")

def main():
    if not CLEAN_FILE.exists():
        raise FileNotFoundError("Run `python -m preprocessing.clean_data` first.")
    df = pd.read_csv(CLEAN_FILE)
    columns = ["airline","flight_number","origin_airport","destination_airport",
               "departure_delay","arrival_delay","cancelled","diverted","month","day",
               "day_of_week","carrier_delay","weather_delay","nas_delay","security_delay",
               "late_aircraft_delay","arrival_delay_outlier","delay_status","route"]
    for col in columns:
        if col not in df:
            df[col] = None
    df = df[columns].where(pd.notna(df[columns]), None)
    conn = connect()
    cur = conn.cursor()
    cur.execute(CREATE_PG if DATABASE_MODE == "postgres" else CREATE_SQLITE)
    if DATABASE_MODE == "postgres":
        cur.execute("TRUNCATE TABLE flights RESTART IDENTITY")
    else:
        cur.execute("DELETE FROM flights")
    marks = ",".join(["%s" if DATABASE_MODE == "postgres" else "?"] * len(columns))
    sql = f"INSERT INTO flights ({','.join(columns)}) VALUES ({marks})"
    rows = list(df.itertuples(index=False, name=None))
    batch = 1000
    for start in range(0, len(rows), batch):
        cur.executemany(sql, rows[start:start+batch])
        print(f"Inserted {min(start+batch,len(rows)):,}/{len(rows):,}")
    conn.commit()
    cur.close()
    conn.close()
    print(f"Loaded {len(rows):,} records into {DATABASE_MODE} database.")

if __name__ == "__main__":
    main()
