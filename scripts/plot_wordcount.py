from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]

INPUT = ROOT / "reports/wordcount/factors_wordcount_sorted.txt"
OUTPUT = ROOT / "reports/wordcount/wordcount_top20_factors.png"

data = []

with INPUT.open(encoding="utf-8") as file:
    for line in file:
        parts = line.rsplit(maxsplit=1)
        if len(parts) == 2:
            data.append((parts[0].replace("_", " "), int(parts[1])))

data = sorted(data, key=lambda x: x[1], reverse=True)[:20]
data.reverse()

labels, values = zip(*data)

plt.figure(figsize=(13, 9))
plt.barh(labels, values)
plt.title("Top 20 Contributing Factors - NYC Collisions")
plt.xlabel("Number of Collisions")
plt.tight_layout()
plt.savefig(OUTPUT, dpi=300, bbox_inches="tight")
plt.close()

print(f"Generated: {OUTPUT}")
