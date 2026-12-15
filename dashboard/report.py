from pathlib import Path
import json

import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "reports"

st.set_page_config(
    page_title="Rapport académique | Big Data et NoSQL",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .block-container {padding-top: 2rem; padding-bottom: 3rem; max-width: 1450px;}
    [data-testid="stSidebar"] {border-right: 1px solid rgba(128,128,128,.2);}
    .report-kicker {font-size:.78rem; letter-spacing:.12em; text-transform:uppercase;
                    color:#7c8da5; font-weight:700;}
    .report-lead {font-size:1.08rem; line-height:1.7; color:var(--text-color);}
    .report-muted {color:var(--text-color); opacity:.72;}
    div[data-testid="stMetric"] {background:rgba(128,128,128,.08); padding:1rem;
                                  border-radius:.75rem;}
</style>
""", unsafe_allow_html=True)

PAGES = [
    "Présentation du projet",
    "Dataset & préparation des données",
    "Architecture Hadoop & HDFS",
    "WordCount",
    "Hadoop Streaming",
    "MongoDB & NoSQL",
    "Résultats & indicateurs",
    "Conclusion & perspectives",
    "Livrables",
]

with st.sidebar:
    st.markdown("## 🎓 Big Data et NoSQL")
    st.caption("RAPPORT ACADÉMIQUE · ISMAGI")
    st.divider()
    page = st.radio("Navigation", PAGES, index=0)
    st.divider()
    st.caption("Projet : Analyse des collisions routières à New York")
    st.caption("Source : NYC Open Data · Dataset h9gi-nx95")

st.markdown('<div class="report-kicker">Rapport de projet · Module Big Data et NoSQL</div>',
            unsafe_allow_html=True)
st.title(page)

def load_json(filename):
    path = REPORTS_DIR / filename
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return None

if page == "Présentation du projet":
    st.markdown(
        '<p class="report-lead">Analyse des collisions routières à New York à partir du jeu '
        'de données officiel <strong>Motor Vehicle Collisions – Crashes</strong>. '
        'Le projet met en œuvre une chaîne de traitement des données, leur stockage distribué '
        'avec Hadoop, des traitements MapReduce avec Hadoop Streaming et une restitution '
        'structurée dans MongoDB.</p>',
        unsafe_allow_html=True,
    )

    st.subheader("Contexte et problématique")
    st.write(
        "Les données relatives aux collisions routières sont volumineuses et comportent "
        "des informations géographiques, temporelles ainsi que des indicateurs de gravité. "
        "L’objectif est de préparer ces données, d’exécuter des traitements distribués et "
        "d’exploiter les résultats afin de comparer les collisions et leurs conséquences "
        "entre les boroughs de New York."
    )

    st.subheader("Objectifs du projet")
    objectives = [
        "Préparer et contrôler la qualité du jeu de données.",
        "Stocker le fichier préparé dans HDFS et examiner sa répartition en blocs.",
        "Réaliser un traitement WordCount sur les facteurs contributifs déclarés.",
        "Développer deux traitements Hadoop Streaming avec deux Mappers et un Reducer partagé.",
        "Importer les résultats agrégés dans MongoDB et exécuter des requêtes analytiques.",
        "Présenter les indicateurs et les résultats dans un rapport interactif.",
    ]
    for item in objectives:
        st.markdown(f"- {item}")

    st.subheader("Périmètre des données")
    c1, c2, c3 = st.columns(3)
    c1.metric("Période étudiée", "Juil. 2012 – Déc. 2026")
    c2.metric("Lignes après préparation", "2 312 315")
    c3.metric("Colonnes préparées", "36")

    st.info(
        "La date maximale observée dans le fichier de qualité est le 10 décembre 2026. "
        "Le mois de décembre 2026 est donc partiel dans l’extraction analysée."
    )

    st.subheader("Technologies mobilisées")
    st.markdown(
        "**Python · Pandas · Matplotlib · Hadoop 3.5.0 · HDFS · Hadoop Streaming · "
        "MongoDB 8.0 · PyMongo · Streamlit**"
    )

    st.subheader("Organisation du rapport")
    st.write(
        "Les sections suivantes documentent successivement la source et la préparation "
        "des données, l’environnement Hadoop, les traitements distribués, la modélisation "
        "MongoDB, puis les résultats, leur interprétation et les livrables."
    )

else:
    st.info(
        "Cette section sera renseignée dans les prochaines étapes de construction du rapport. "
        "Les commandes, extraits de code, sorties réelles et captures d’écran seront ajoutés "
        "à partir des éléments du dépôt."
    )

st.divider()
st.caption(
    "Rapport académique · Module Big Data et NoSQL · "
    "Source : NYC Open Data – Motor Vehicle Collisions - Crashes (h9gi-nx95)"
)
