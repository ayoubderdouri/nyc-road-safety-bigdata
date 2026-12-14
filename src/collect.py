from __future__ import annotations

import csv
import json
import logging
import time
from pathlib import Path

import requests

from config.settings import (
    API_URL, APP_TOKEN, END_DATE, PAGE_SIZE, RAW_CSV,
    REQUEST_RETRIES, REQUEST_TIMEOUT, START_DATE,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
log = logging.getLogger("collect")

# Keep this list explicit: it documents the source fields required by the project.
FIELDS = [
    "collision_id", "crash_date", "crash_time", "borough", "zip_code",
    "latitude", "longitude", "on_street_name", "off_street_name", "cross_street_name",
    "number_of_persons_injured", "number_of_persons_killed",
    "number_of_pedestrians_injured", "number_of_pedestrians_killed",
    "number_of_cyclist_injured", "number_of_cyclist_killed",
    "number_of_motorist_injured", "number_of_motorist_killed",
    "contributing_factor_vehicle_1", "contributing_factor_vehicle_2",
    "vehicle_type_code1", "vehicle_type_code2",
]
CHECKPOINT = RAW_CSV.with_suffix(".checkpoint.json")


def build_where(last_id: int | None) -> str:
    clauses = [f"crash_date >= '{START_DATE}T00:00:00'"]
    if END_DATE:
        clauses.append(f"crash_date < '{END_DATE}T00:00:00'")
    if last_id is not None:
        clauses.append(f"collision_id > '{last_id}'")
    return " AND ".join(clauses)


def request_page(session: requests.Session, last_id: int | None) -> list[dict]:
    params = {
        "$select": ",".join(FIELDS),
        "$where": build_where(last_id),
        "$order": "collision_id ASC",
        "$limit": PAGE_SIZE,
    }
    for attempt in range(1, REQUEST_RETRIES + 1):
        try:
            response = session.get(API_URL, params=params, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, list):
                raise ValueError("Unexpected API response: expected a JSON array")
            return payload
        except (requests.RequestException, ValueError) as exc:
            if attempt == REQUEST_RETRIES:
                raise
            wait = min(2 ** attempt, 30)
            log.warning("Request failed (%s/%s): %s. Retry in %ss", attempt, REQUEST_RETRIES, exc, wait)
            time.sleep(wait)
    return []


def load_checkpoint() -> dict:
    if CHECKPOINT.exists():
        try:
            return json.loads(CHECKPOINT.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            log.warning("Checkpoint unreadable; starting a fresh collection.")
    return {"last_id": None, "rows": 0}


def save_checkpoint(state: dict) -> None:
    temp = CHECKPOINT.with_suffix(".tmp")
    temp.write_text(json.dumps(state, indent=2), encoding="utf-8")
    temp.replace(CHECKPOINT)


def collect() -> None:
    state = load_checkpoint()
    write_header = not RAW_CSV.exists() or RAW_CSV.stat().st_size == 0
    headers = {"X-App-Token": APP_TOKEN} if APP_TOKEN else {}
    session = requests.Session()
    session.headers.update(headers)
    log.info("Starting collection from %s; last collision_id=%s", START_DATE, state["last_id"])

    with RAW_CSV.open("a", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS, extrasaction="ignore")
        if write_header:
            writer.writeheader()

        while True:
            rows = request_page(session, state["last_id"])
            if not rows:
                log.info("No more rows returned.")
                break

            for row in rows:
                writer.writerow({field: row.get(field, "") for field in FIELDS})

            file.flush()
            ids = [str(row["collision_id"]) for row in rows if row.get("collision_id") not in (None, "")]
            if not ids:
                raise RuntimeError("API page contains no collision_id; cannot safely resume.")
            state["last_id"] = max(ids)
            state["rows"] += len(rows)
            save_checkpoint(state)
            log.info("Collected %s rows in this run; last collision_id=%s; total=%s",
                     len(rows), state["last_id"], state["rows"])

            if len(rows) < PAGE_SIZE:
                break

    log.info("Collection finished. Raw file: %s", RAW_CSV)


if __name__ == "__main__":
    collect()
