from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.clean import clean
from src.quality import create_quality_report
from src.analysis import analyze
from src.visualize import visualize
from src.comparison import compare_before_after

if __name__ == "__main__":
    print("\n[1/5] Cleaning local data/raw/dataset.csv")
    clean()
    print("\n[2/5] Data quality")
    create_quality_report()
    print("\n[3/5] Before/after cleaning comparison")
    compare_before_after()
    print("\n[4/5] Analysis and KPIs")
    analyze()
    print("\n[5/5] Visualisations")
    visualize()
    print("\nPipeline finished. Start dashboard with: streamlit run app/dashboard.py")
