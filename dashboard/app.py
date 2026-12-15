import streamlit as st
import pandas as pd
from pymongo import MongoClient

st.set_page_config(
    page_title="NYC Road Safety Dashboard",
    page_icon="🚦",
    layout="wide"
)

st.title("🚦 NYC Road Safety Dashboard")
st.caption("NYC Motor Vehicle Collisions Analysis")
st.info("Data period: July 2012 – December 2026")

# MongoDB connection
@st.cache_resource
def get_collection():
    client = MongoClient("mongodb://127.0.0.1:27017/")
    return client["nyc_road_safety"]["borough_statistics"]

collection = get_collection()

documents = list(collection.find({}, {"_id": 0}).sort("borough", 1))

if not documents:
    st.error("No data found in MongoDB.")
    st.stop()

df = pd.DataFrame(documents)

# Calculate KPIs
total_collisions = int(df["collisions"].sum())
total_injured = int(df["injured"].sum())
total_killed = int(df["killed"].sum())

injury_rate = (
    total_injured / total_collisions * 100
    if total_collisions else 0
)

fatality_rate = (
    total_killed / total_collisions * 100
    if total_collisions else 0
)

# Five KPIs
st.subheader("Key Performance Indicators")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Total Collisions", f"{total_collisions:,}")
col2.metric("Total Injured", f"{total_injured:,}")
col3.metric("Total Killed", f"{total_killed:,}")
col4.metric("Injury Rate", f"{injury_rate:.2f}%")
col5.metric("Fatality Rate", f"{fatality_rate:.3f}%")

st.divider()

# Charts
st.subheader("Analysis by Borough")

chart1, chart2 = st.columns(2)

with chart1:
    st.markdown("**Collisions by Borough**")
    st.bar_chart(df.set_index("borough")["collisions"])

with chart2:
    st.markdown("**Persons Injured by Borough**")
    st.bar_chart(df.set_index("borough")["injured"])

st.markdown("**Persons Killed by Borough**")
st.bar_chart(df.set_index("borough")["killed"])

# Detailed data
with st.expander("View detailed statistics"):
    st.dataframe(df, use_container_width=True)

st.caption("Data source: NYC Motor Vehicle Collisions dataset | Storage: MongoDB")
