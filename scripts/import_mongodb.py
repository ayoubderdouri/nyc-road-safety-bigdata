import pandas as pd
from pymongo import MongoClient
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "reports" / "streaming"

client = MongoClient("mongodb://127.0.0.1:27017/")
db = client["nyc_road_safety"]
collection = db["borough_statistics"]

def load_tsv(filename):
    return pd.read_csv(
        REPORT_DIR / filename,
        sep="\t",
        header=None,
        names=["borough", "metric", "value"]
    )

collisions = load_tsv("collisions_by_borough.tsv")
injuries = load_tsv("injuries_by_borough.tsv")

documents = []

for borough in collisions["borough"].unique():
    collision_count = int(
        collisions.loc[collisions["borough"] == borough, "value"].iloc[0]
    )

    injured = int(
        injuries.loc[
            (injuries["borough"] == borough) &
            (injuries["metric"] == "injured"), "value"
        ].iloc[0]
    )

    killed = int(
        injuries.loc[
            (injuries["borough"] == borough) &
            (injuries["metric"] == "killed"), "value"
        ].iloc[0]
    )

    documents.append({
        "borough": borough,
        "collisions": collision_count,
        "injured": injured,
        "killed": killed
    })

collection.delete_many({})
collection.insert_many(documents)

print(f"Successfully imported {len(documents)} documents.")

for document in collection.find({}, {"_id": 0}).sort("borough", 1):
    print(document)

client.close()
