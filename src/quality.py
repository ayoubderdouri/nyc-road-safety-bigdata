from __future__ import annotations

import json

import pandas as pd

from config.settings import CLEAN_CSV, DATASET_CSV, REPORTS_DIR


def create_quality_report() -> dict:
    if not CLEAN_CSV.exists():
        raise FileNotFoundError("Clean dataset not found. Run src.clean first.")

    df = pd.read_csv(CLEAN_CSV, low_memory=False)
    lat = pd.to_numeric(df["latitude"], errors="coerce")
    lon = pd.to_numeric(df["longitude"], errors="coerce")
    invalid_geo = lat.isna() | lon.isna() | ~lat.between(40.4, 41.0) | ~lon.between(-74.3, -73.6)

    report = {
        "raw_file_exists": DATASET_CSV.exists(),
        "clean_rows": int(len(df)),
        "columns": int(len(df.columns)),
        "duplicate_collision_ids": int(df["collision_id"].duplicated().sum()),
        "missing_values": {k: int(v) for k, v in df.isna().sum().items()},
        "date_min": str(df["crash_date"].min()) if len(df) else None,
        "date_max": str(df["crash_date"].max()) if len(df) else None,
        "missing_or_out_of_nyc_coordinates": int(invalid_geo.sum()),
    }
    path = REPORTS_DIR / "data_quality.json"
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Quality report saved: {path}")
    return report


if __name__ == "__main__":
    create_quality_report()
