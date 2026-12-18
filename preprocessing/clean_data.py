from pathlib import Path
import os
import sys
from pathlib import Path

# Add the main project folder to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import numpy as np
from config import RAW_FILE, CLEAN_FILE

RENAME = {
    "AIRLINE": "airline", "FLIGHT_NUMBER": "flight_number",
    "ORIGIN_AIRPORT": "origin_airport", "DESTINATION_AIRPORT": "destination_airport",
    "DEPARTURE_DELAY": "departure_delay", "ARRIVAL_DELAY": "arrival_delay",
    "CANCELLED": "cancelled", "DIVERTED": "diverted", "MONTH": "month",
    "DAY": "day", "DAY_OF_WEEK": "day_of_week", "SCHEDULED_DEPARTURE": "scheduled_departure",
    "DEPARTURE_TIME": "departure_time", "SCHEDULED_ARRIVAL": "scheduled_arrival",
    "ARRIVAL_TIME": "arrival_time", "AIR_SYSTEM_DELAY": "nas_delay",
    "SECURITY_DELAY": "security_delay", "AIRLINE_DELAY": "carrier_delay",
    "LATE_AIRCRAFT_DELAY": "late_aircraft_delay", "WEATHER_DELAY": "weather_delay"
}
NUMERIC = ["flight_number","departure_delay","arrival_delay","cancelled","diverted",
           "month","day","day_of_week","scheduled_departure","departure_time",
           "scheduled_arrival","arrival_time","carrier_delay","weather_delay",
           "nas_delay","security_delay","late_aircraft_delay"]

def main():
    if not RAW_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {RAW_FILE}\nDownload the Kaggle flights.csv and place it in data/raw/."
        )
    max_rows = int(os.getenv("MAX_ROWS", "100000"))
    # Deterministic sample for manageable local and cloud database loading.
    df = pd.read_csv(RAW_FILE, nrows=None if max_rows <= 0 else None)
    if max_rows > 0 and len(df) > max_rows:
        df = df.sample(n=max_rows, random_state=42)
    df.columns = [c.strip().upper() for c in df.columns]
    df = df.rename(columns=RENAME)

    required = ["airline","origin_airport","destination_airport","cancelled","month"]
    missing_cols = [c for c in required if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Dataset is missing expected columns: {missing_cols}")

    for col in ["airline","origin_airport","destination_airport"]:
        df[col] = df[col].astype("string").str.strip().str.upper()
        df[col] = df[col].replace({"": pd.NA, "NAN": pd.NA, "NONE": pd.NA})

    for col in NUMERIC:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    before = len(df)
    df = df.drop_duplicates()
    df = df.dropna(subset=["airline","origin_airport","destination_airport","month","cancelled"])
    df["cancelled"] = df["cancelled"].fillna(0).astype(int)
    if "diverted" in df:
        df["diverted"] = df["diverted"].fillna(0).astype(int)
    # Preserve NULL arrival_delay for cancelled/diverted flights.
    if "arrival_delay" in df:
        df.loc[df["cancelled"].eq(1), "arrival_delay"] = np.nan

    # IQR flags are retained; genuine extreme delay observations are not discarded.
    if "arrival_delay" in df:
        valid = df["arrival_delay"].dropna()
        if len(valid):
            q1, q3 = valid.quantile([0.25, 0.75])
            iqr = q3 - q1
            low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
            df["arrival_delay_outlier"] = (
                df["arrival_delay"].lt(low) | df["arrival_delay"].gt(high)
            ).fillna(False).astype(int)
        else:
            df["arrival_delay_outlier"] = 0
    else:
        df["arrival_delay_outlier"] = 0

    if "month" in df:
        df["month"] = df["month"].astype("Int64")
    if "arrival_delay" in df:
        df["delay_status"] = np.select(
            [df["cancelled"].eq(1), df["arrival_delay"].isna(), df["arrival_delay"].gt(15)],
            ["Cancelled", "Unknown", "Delayed"],
            default="On-time"
        )
    df["route"] = df["origin_airport"].astype(str) + "-" + df["destination_airport"].astype(str)

    # One-hot encoding is generated as a separate modelling-ready dataset, not
    # forced into the main relational table.
    encoded = pd.get_dummies(df[["airline"]], prefix="airline", dtype=int)
    encoded_path = CLEAN_FILE.parent / "airline_encoded_features.csv"
    CLEAN_FILE.parent.mkdir(parents=True, exist_ok=True)
    encoded.to_csv(encoded_path, index=False)

    df.to_csv(CLEAN_FILE, index=False)
    print(f"Rows before duplicate/required-field cleaning: {before:,}")
    print(f"Rows after cleaning: {len(df):,}")
    print(f"Removed: {before-len(df):,}")
    print(f"Missing values by column:\n{df.isna().sum().to_string()}")
    print(f"Cleaned dataset: {CLEAN_FILE}")
    print(f"Encoding output: {encoded_path}")

if __name__ == "__main__":
    main()
