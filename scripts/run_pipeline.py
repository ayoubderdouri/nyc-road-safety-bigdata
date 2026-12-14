from src.collect import collect
from src.clean import clean
from src.quality import create_quality_report
from src.analysis import analyze
from src.visualize import visualize

if __name__ == "__main__":
    print("\n[1/5] Collect")
    collect()
    print("\n[2/5] Cleaning")
    clean()
    print("\n[3/5] Data quality")
    create_quality_report()
    print("\n[4/5] Analysis and KPIs")
    analyze()
    print("\n[5/5] Visualisations")
    visualize()
    print("\nPipeline finished. Start dashboard with: streamlit run app/dashboard.py")
