from __future__ import annotations

import re
import pandas as pd

from config.settings import CLEAN_CSV, DATASET_CSV


NUMERIC_COLUMNS = [
    "latitude", "longitude",
    "number_of_persons_injured", "number_of_persons_killed",
    "number_of_pedestrians_injured", "number_of_pedestrians_killed",
    "number_of_cyclist_injured", "number_of_cyclist_killed",
    "number_of_motorist_injured", "number_of_motorist_killed",
]


def normalize_column_name(name: str) -> str:
    """Convert source headers such as 'CRASH DATE' to 'crash_date'."""
    name = name.replace("\ufeff", "").strip().lower()
    return re.sub(r"[^a-z0-9]+", "_", name).strip("_")


def clean() -> pd.DataFrame:
    if not DATASET_CSV.exists():
        raise FileNotFoundError(
            f"Dataset introuvable : {DATASET_CSV}\n"
            "Place le fichier CSV téléchargé dans data/raw/dataset.csv."
        )

    print(f"Reading local dataset: {DATASET_CSV}")
    df = pd.read_csv(DATASET_CSV, low_memory=False)
    df.columns = [normalize_column_name(str(column)) for column in df.columns]

    required_columns = {"collision_id", "crash_date"}
    missing = required_columns.difference(df.columns)
    if missing:
        raise ValueError(
            "Colonnes obligatoires absentes du CSV après normalisation : "
            + ", ".join(sorted(missing))
            + f"\nColonnes détectées : {', '.join(df.columns)}"
        )

    # Keep collision_id as text to avoid numeric precision loss.
    df["collision_id"] = df["collision_id"].astype("string").str.strip()

    # Some source coordinate values use a comma as the decimal separator
    # (e.g. 40,696198). Normalize only these two columns before conversion.
    for column in ("latitude", "longitude"):
        if column in df.columns:
            df[column] = (
                df[column]
                .astype("string")
                .str.strip()
                .str.replace(",", ".", regex=False)
            )

    for column in NUMERIC_COLUMNS:
        if column in df.columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")

    df["crash_date"] = pd.to_datetime(df["crash_date"], errors="coerce")
    if "crash_time" in df.columns:
        df["crash_time"] = df["crash_time"].astype("string").str.strip()

    for column in df.select_dtypes(include=["object", "string"]).columns:
        df[column] = df[column].astype("string").str.strip()
        df[column] = df[column].replace({"": pd.NA, "nan": pd.NA, "None": pd.NA})

    df = df.drop_duplicates(subset=["collision_id"], keep="last")
    df = df[df["collision_id"].notna() & (df["collision_id"] != "")]
    df = df[df["crash_date"].notna()]

    df["year"] = df["crash_date"].dt.year.astype("Int64")
    df["month"] = df["crash_date"].dt.month.astype("Int64")
    df["year_month"] = df["crash_date"].dt.to_period("M").astype("string")
    df["day_of_week"] = df["crash_date"].dt.day_name()

    if "crash_time" in df.columns:
        df["hour"] = pd.to_datetime(
            df["crash_time"], format="%H:%M", errors="coerce"
        ).dt.hour.astype("Int64")
    else:
        df["hour"] = pd.Series(pd.NA, index=df.index, dtype="Int64")

    count_columns = [c for c in NUMERIC_COLUMNS if c.startswith("number_of_")]
    for column in count_columns:
        if column not in df.columns:
            df[column] = 0
        df[column] = df[column].fillna(0).clip(lower=0)

    for column in [
        "number_of_persons_injured", "number_of_persons_killed",
        "number_of_pedestrians_injured", "number_of_pedestrians_killed",
        "number_of_cyclist_injured", "number_of_cyclist_killed",
        "number_of_motorist_injured", "number_of_motorist_killed",
    ]:
        if column not in df.columns:
            df[column] = 0

    df["has_injury_or_fatality"] = (
        (df["number_of_persons_injured"] > 0)
        | (df["number_of_persons_killed"] > 0)
    )
    df["severity_score"] = (
        df["number_of_persons_injured"] * 3
        + df["number_of_persons_killed"] * 10
    )

    df.to_csv(CLEAN_CSV, index=False, encoding="utf-8-sig")
    print(f"Cleaned dataset: {len(df):,} rows -> {CLEAN_CSV}")
    print(f"Normalized columns: {len(df.columns)}")
    return df


if __name__ == "__main__":
    clean()
