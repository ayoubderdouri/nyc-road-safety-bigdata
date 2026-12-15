import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_DIR = BASE_DIR / "reports" / "streaming"
OUTPUT_DIR = INPUT_DIR
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def load_result(filename):
    df = pd.read_csv(
        INPUT_DIR / filename,
        sep="\t",
        header=None,
        names=["borough", "metric", "value"]
    )
    return df

# 1. Collisions
collisions = load_result("collisions_by_borough.tsv")

plt.figure(figsize=(10, 6))
plt.bar(collisions["borough"], collisions["value"])
plt.title("Number of Collisions by Borough")
plt.xlabel("Borough")
plt.ylabel("Number of Collisions")
plt.xticks(rotation=20)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "collisions_by_borough.png", dpi=150)
plt.close()

# 2. Injuries
injuries = load_result("injuries_by_borough.tsv")

for metric, title, filename, ylabel in [
    ("injured", "Number of Persons Injured by Borough",
     "injuries_by_borough.png", "Persons Injured"),
    ("killed", "Number of Persons Killed by Borough",
     "killed_by_borough.png", "Persons Killed")
]:
    data = injuries[injuries["metric"] == metric]

    plt.figure(figsize=(10, 6))
    plt.bar(data["borough"], data["value"])
    plt.title(title)
    plt.xlabel("Borough")
    plt.ylabel(ylabel)
    plt.xticks(rotation=20)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / filename, dpi=150)
    plt.close()

print("Streaming charts generated successfully:")
for filename in [
    "collisions_by_borough.png",
    "injuries_by_borough.png",
    "killed_by_borough.png"
]:
    print(OUTPUT_DIR / filename)
