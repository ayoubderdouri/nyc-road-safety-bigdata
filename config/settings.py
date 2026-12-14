from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env")

DATASET_ID = os.getenv("DATASET_ID", "h9gi-nx95")
API_URL = f"https://data.cityofnewyork.us/resource/{DATASET_ID}.json"
START_DATE = os.getenv("START_DATE", "2020-01-01")
END_DATE = os.getenv("END_DATE", "").strip() or None
PAGE_SIZE = min(max(int(os.getenv("PAGE_SIZE", "50000")), 1), 50000)
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "90"))
REQUEST_RETRIES = int(os.getenv("REQUEST_RETRIES", "5"))
APP_TOKEN = os.getenv("APP_TOKEN", "").strip() or None

DATA_DIR = ROOT_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
REPORTS_DIR = ROOT_DIR / "reports"

for directory in (RAW_DIR, PROCESSED_DIR, REPORTS_DIR):
    directory.mkdir(parents=True, exist_ok=True)

RAW_CSV = RAW_DIR / "collisions_raw.csv"
CLEAN_CSV = PROCESSED_DIR / "collisions_clean.csv"
