from __future__ import annotations

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import folium
from folium.plugins import HeatMap

from config.settings import CLEAN_CSV, REPORTS_DIR


def visualize() -> None:
    if not CLEAN_CSV.exists():
        raise FileNotFoundError("Clean dataset not found. Run src.clean first.")
    df = pd.read_csv(CLEAN_CSV, low_memory=False)

    def save_bar(column: str, title: str, filename: str, top: int = 15) -> None:
        data = df[column].fillna("Unknown").value_counts().head(top).sort_values()
        if data.empty:
            return
        ax = data.plot(kind="barh", figsize=(10, 6))
        ax.set_title(title)
        ax.set_xlabel("Number of collisions")
        ax.set_ylabel("")
        plt.tight_layout()
        plt.savefig(REPORTS_DIR / filename, dpi=150)
        plt.close()

    save_bar("borough", "Collisions by borough", "collisions_by_borough.png")
    save_bar("contributing_factor_vehicle_1", "Top reported contributing factors", "top_contributing_factors.png")

    monthly = df.groupby("year_month").size().sort_index()
    if not monthly.empty:
        ax = monthly.plot(figsize=(12, 5))
        ax.set_title("Collisions by month")
        ax.set_xlabel("Month")
        ax.set_ylabel("Collisions")
        plt.tight_layout()
        plt.savefig(REPORTS_DIR / "collisions_by_month.png", dpi=150)
        plt.close()

    geo = df.dropna(subset=["latitude", "longitude"]).copy()
    geo = geo[geo["latitude"].between(40.4, 41.0) & geo["longitude"].between(-74.3, -73.6)]
    if not geo.empty:
        # Limit points for a responsive HTML map; keep all rows for statistical analysis.
        sample = geo.sample(min(50000, len(geo)), random_state=42)
        map_nyc = folium.Map(location=[40.7128, -74.0060], zoom_start=10, tiles="CartoDB positron")
        HeatMap(sample[["latitude", "longitude"]].values.tolist(), radius=7, blur=10).add_to(map_nyc)
        map_nyc.save(REPORTS_DIR / "collision_heatmap.html")

    print(f"Visualisations saved in {REPORTS_DIR}")


if __name__ == "__main__":
    visualize()
