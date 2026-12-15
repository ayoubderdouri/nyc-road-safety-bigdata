from __future__ import annotations

import json

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from config.settings import CLEAN_CSV, DATASET_CSV, REPORTS_DIR
from src.clean import normalize_column_name


def _load_csv(path, normalize=False):
    if not path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {path}")
    frame = pd.read_csv(path, low_memory=False)
    if normalize:
        frame.columns = [normalize_column_name(str(c)) for c in frame.columns]
    return frame


def compare_before_after() -> dict:
    raw = _load_csv(DATASET_CSV, normalize=True)
    cleaned = _load_csv(CLEAN_CSV)
    common = [c for c in raw.columns if c in cleaned.columns]
    if not common:
        raise ValueError("Aucune colonne commune entre les fichiers brut et nettoyé.")

    raw_missing = raw[common].isna().sum().astype(int)
    clean_missing = cleaned[common].isna().sum().astype(int)
    by_column = pd.DataFrame({
        "column": common,
        "before_cleaning": [int(raw_missing[c]) for c in common],
        "after_cleaning": [int(clean_missing[c]) for c in common],
    })

    raw_rows, clean_rows = int(len(raw)), int(len(cleaned))
    summary = {
        "raw_rows": raw_rows,
        "cleaned_rows": clean_rows,
        "rows_removed_net": raw_rows - clean_rows,
        "rows_retained_percent": round(clean_rows / raw_rows * 100, 2) if raw_rows else 0,
        "raw_columns": int(len(raw.columns)),
        "cleaned_columns": int(len(cleaned.columns)),
        "common_columns_compared": len(common),
        "raw_missing_values_total": int(raw[common].isna().sum().sum()),
        "cleaned_missing_values_total": int(cleaned[common].isna().sum().sum()),
        "raw_duplicate_collision_ids": int(raw["collision_id"].duplicated().sum()) if "collision_id" in raw else None,
        "cleaned_duplicate_collision_ids": int(cleaned["collision_id"].duplicated().sum()) if "collision_id" in cleaned else None,
        "method": "Missing values are compared only on columns common to raw and cleaned files. Derived columns are excluded. Rows removed is the net difference between input and output row counts.",
    }

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    (REPORTS_DIR / "before_after_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    by_column.to_csv(REPORTS_DIR / "missing_values_by_column_before_after.csv", index=False)

    fig, ax = plt.subplots(figsize=(8, 5))
    vals = [raw_rows, clean_rows]
    bars = ax.bar(["Before cleaning", "After cleaning"], vals)
    ax.set_title("Number of records before and after cleaning")
    ax.set_ylabel("Number of records")
    ax.bar_label(bars, labels=[f"{v:,}" for v in vals])
    ax.grid(axis="y", alpha=.25)
    fig.tight_layout()
    fig.savefig(REPORTS_DIR / "comparison_rows_before_after.png", dpi=160)
    plt.close(fig)

    chart = by_column.sort_values("before_cleaning", ascending=False).head(25).sort_values("before_cleaning")
    if not chart.empty:
        fig, ax = plt.subplots(figsize=(11, max(6, len(chart) * .32)))
        y = list(range(len(chart)))
        h = .38
        ax.barh([v-h/2 for v in y], chart["before_cleaning"], height=h, label="Before cleaning")
        ax.barh([v+h/2 for v in y], chart["after_cleaning"], height=h, label="After cleaning")
        ax.set_yticks(y, chart["column"])
        ax.set_xlabel("Number of missing values")
        ax.set_title("Missing values by column: before vs after cleaning (top 25)")
        ax.legend()
        ax.grid(axis="x", alpha=.25)
        fig.tight_layout()
        fig.savefig(REPORTS_DIR / "comparison_missing_values_before_after.png", dpi=160)
        plt.close(fig)

    totals = [summary["raw_missing_values_total"], summary["cleaned_missing_values_total"]]
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(["Before cleaning", "After cleaning"], totals)
    ax.set_title("Total missing values before and after cleaning")
    ax.set_ylabel("Number of missing values (common columns)")
    ax.bar_label(bars, labels=[f"{v:,}" for v in totals])
    ax.grid(axis="y", alpha=.25)
    fig.tight_layout()
    fig.savefig(REPORTS_DIR / "comparison_missing_totals_before_after.png", dpi=160)
    plt.close(fig)

    print(f"Rows: {raw_rows:,} -> {clean_rows:,} (net change: {raw_rows-clean_rows:,})")
    print(f"Missing values: {totals[0]:,} -> {totals[1]:,}")
    print(f"Outputs saved to {REPORTS_DIR}")
    return summary


if __name__ == "__main__":
    compare_before_after()
