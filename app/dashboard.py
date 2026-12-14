from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"

st.set_page_config(page_title="NYC Road Safety", page_icon="🚦", layout="wide")
st.title("NYC Road Safety Analysis")
st.caption("Motor Vehicle Collisions – Crashes | NYPD / NYC Open Data")

def load(name: str):
    path = REPORTS / f"{name}.csv"
    return pd.read_csv(path) if path.exists() else None

kpis = load("kpis")
if kpis is None:
    st.warning("Aucun résultat disponible. Exécutez d'abord : python scripts/run_pipeline.py")
    st.stop()

row = kpis.iloc[0]
cols = st.columns(4)
cols[0].metric("Collisions", f"{int(row.total_accidents):,}")
cols[1].metric("Personnes blessées", f"{int(row.persons_injured):,}")
cols[2].metric("Personnes décédées", f"{int(row.persons_killed):,}")
cols[3].metric("Accidents graves*", f"{int(row.serious_accidents):,}")
st.caption("*Accident avec au moins une personne blessée ou décédée.")

borough = load("by_borough")
monthly = load("by_month")
hourly = load("by_hour")
factors = load("by_factor")
streets = load("by_street")

left, right = st.columns(2)
if borough is not None:
    left.subheader("Collisions par borough")
    left.plotly_chart(px.bar(borough.sort_values("accidents"), x="accidents", y="borough", orientation="h"), use_container_width=True)
if monthly is not None:
    right.subheader("Evolution mensuelle")
    right.plotly_chart(px.line(monthly, x="year_month", y="accidents"), use_container_width=True)

left, right = st.columns(2)
if hourly is not None:
    left.subheader("Collisions par heure")
    left.plotly_chart(px.bar(hourly, x="hour", y="accidents"), use_container_width=True)
if factors is not None:
    right.subheader("Facteurs contributifs déclarés")
    right.plotly_chart(px.bar(factors.sort_values("accidents"), x="accidents", y="contributing_factor_vehicle_1", orientation="h"), use_container_width=True)

if streets is not None:
    st.subheader("20 rues à examiner (tri selon décès, blessures et volume)")
    st.dataframe(streets, use_container_width=True, hide_index=True)

st.info("Les données NYPD sont préliminaires et peuvent être révisées. Les facteurs sont ceux déclarés dans le rapport, pas nécessairement une cause unique.")
