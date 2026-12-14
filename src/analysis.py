from __future__ import annotations

import pandas as pd

from config.settings import CLEAN_CSV, REPORTS_DIR


def analyze() -> dict[str, pd.DataFrame]:
    if not CLEAN_CSV.exists():
        raise FileNotFoundError("Clean dataset not found. Run src.clean first.")
    df = pd.read_csv(CLEAN_CSV, low_memory=False)

    serious_mask = (
        (df["number_of_persons_injured"].fillna(0) > 0) |
        (df["number_of_persons_killed"].fillna(0) > 0)
    )
    total = pd.DataFrame([{
        "total_accidents": len(df),
        "persons_injured": int(df["number_of_persons_injured"].sum()),
        "persons_killed": int(df["number_of_persons_killed"].sum()),
        "pedestrians_injured": int(df["number_of_pedestrians_injured"].sum()),
        "pedestrians_killed": int(df["number_of_pedestrians_killed"].sum()),
        "cyclists_injured": int(df["number_of_cyclist_injured"].sum()),
        "cyclists_killed": int(df["number_of_cyclist_killed"].sum()),
        "motorists_injured": int(df["number_of_motorist_injured"].sum()),
        "motorists_killed": int(df["number_of_motorist_killed"].sum()),
        "serious_accidents": int(serious_mask.sum()),
    }])

    by_borough = (df.groupby("borough", dropna=False)
                  .agg(accidents=("collision_id", "count"),
                       injured=("number_of_persons_injured", "sum"),
                       killed=("number_of_persons_killed", "sum"),
                       pedestrians_injured=("number_of_pedestrians_injured", "sum"),
                       pedestrians_killed=("number_of_pedestrians_killed", "sum"),
                       cyclists_injured=("number_of_cyclist_injured", "sum"),
                       cyclists_killed=("number_of_cyclist_killed", "sum"))
                  .reset_index())
    # Exploratory weighted score; these weights are project assumptions, not an official index.
    by_borough["priority_score"] = (
        by_borough["accidents"] +
        3 * by_borough["injured"] +
        10 * by_borough["killed"]
    )
    by_borough = by_borough.sort_values("priority_score", ascending=False)

    by_month = df.groupby("year_month").agg(
        accidents=("collision_id", "count"),
        injured=("number_of_persons_injured", "sum"),
        killed=("number_of_persons_killed", "sum")
    ).reset_index().sort_values("year_month")

    by_hour = df.groupby("hour", dropna=True).agg(
        accidents=("collision_id", "count"),
        injured=("number_of_persons_injured", "sum"),
        killed=("number_of_persons_killed", "sum")
    ).reset_index().sort_values("hour")

    by_day = df.groupby("day_of_week", dropna=True).agg(
        accidents=("collision_id", "count"),
        injured=("number_of_persons_injured", "sum"),
        killed=("number_of_persons_killed", "sum")
    ).reset_index()

    by_factor = (df[df["contributing_factor_vehicle_1"].notna()]
                 .groupby("contributing_factor_vehicle_1")
                 .agg(accidents=("collision_id", "count"),
                      injured=("number_of_persons_injured", "sum"),
                      killed=("number_of_persons_killed", "sum"))
                 .reset_index().sort_values("accidents", ascending=False).head(15))

    by_street = (df[df["on_street_name"].notna()]
                 .groupby("on_street_name")
                 .agg(accidents=("collision_id", "count"),
                      injured=("number_of_persons_injured", "sum"),
                      killed=("number_of_persons_killed", "sum"))
                 .reset_index().sort_values(
                     ["killed", "injured", "accidents"], ascending=False
                 ).head(20))

    outputs = {
        "kpis": total, "by_borough": by_borough, "by_month": by_month,
        "by_hour": by_hour, "by_day": by_day, "by_factor": by_factor,
        "by_street": by_street,
    }
    for name, table in outputs.items():
        table.to_csv(REPORTS_DIR / f"{name}.csv", index=False, encoding="utf-8-sig")
    print(f"Analysis outputs saved in {REPORTS_DIR}")
    return outputs


if __name__ == "__main__":
    analyze()
