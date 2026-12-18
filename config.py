import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

DATABASE_MODE = os.getenv("DATABASE_MODE", "sqlite").lower()
SQLITE_PATH = BASE_DIR / os.getenv("SQLITE_PATH", "instance/aeroinsights.db")
DATABASE_URL = os.getenv("DATABASE_URL", "")
SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "dev-only-change-me")
RAW_FILE = BASE_DIR / "data" / "raw" / "flights.csv"
CLEAN_FILE = BASE_DIR / "data" / "processed" / "cleaned_flights.csv"
CHART_DIR = BASE_DIR / "static" / "charts"
