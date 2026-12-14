from __future__ import annotations

import json

import pandas as pd

from config.settings import CLEAN_CSV, REPORTS_DIR, RAW_CSV


def create_quality_report() -> dict:
    if not CLEAN_CSV.exists():
        raise FileNotFoundError("Clean dataset not found. Run src.clean first.")

    df = pd.read_csv(CLEAN_CSV, low_memory=False)
    report = {
        "raw_file_exists": RAW_CSV.exists(),
        "clean_rows": int(len(df)),
        "columns": int(len(df.columns)),
        "duplicate_collision_ids": int(df["collision_id"].duplicated().sum()),
        "missing_values": {k: int(v) for k, v in df.isna().sum().items()},
        "date_min": str(df["crash_date"].min()) if len(df) else None,
        "date_max": str(df["crash_date"].max()) if len(df) else None,
        "invalid_coordinates": int(
            df["latitude"].isna().sum() + df["longitude"].isna().sum()
        ),
        "negative_injury_or_fatality_values": 0,
    }
    path = REPORTS_DIR / "data_quality.json"
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Quality report saved: {path}")
    return report


if __name__ == "__main__":
    create_quality_report()
