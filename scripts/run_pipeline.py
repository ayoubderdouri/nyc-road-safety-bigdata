from pathlib import Path
import sys

# Allow running this file directly from the repository root on Windows/macOS/Linux.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.clean import clean
from src.quality import create_quality_report
from src.analysis import analyze
from src.visualize import visualize

if __name__ == "__main__":
    print("\n[1/4] Cleaning local data/raw/dataset.csv")
    clean()
    print("\n[2/4] Data quality")
    create_quality_report()
    print("\n[3/4] Analysis and KPIs")
    analyze()
    print("\n[4/4] Visualisations")
    visualize()
    print("\nPipeline finished. Start dashboard with: streamlit run app/dashboard.py")
