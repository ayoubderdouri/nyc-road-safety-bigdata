from pathlib import Path
import json
import os

import pandas as pd
import streamlit as st
from pymongo import MongoClient
from pymongo.errors import PyMongoError

BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "reports"

st.set_page_config(page_title="Rapport académique | Big Data et NoSQL", page_icon="🎓", layout="wide")
st.markdown("""
<style>
.block-container{padding-top:2rem;padding-bottom:3rem;max-width:1450px}
[data-testid="stSidebar"]{border-right:1px solid rgba(128,128,128,.2)}
.report-kicker{font-size:.78rem;letter-spacing:.12em;text-transform:uppercase;color:#7c8da5;font-weight:700}
.report-lead{font-size:1.08rem;line-height:1.7}
div[data-testid="stMetric"]{background:rgba(128,128,128,.08);padding:1rem;border-radius:.75rem}
</style>
""", unsafe_allow_html=True)

PAGES = [
    "Présentation du projet", "Dataset & préparation des données",
    "Architecture Hadoop & HDFS", "WordCount", "Hadoop Streaming",
    "MongoDB & NoSQL", "Résultats & indicateurs",
    "Conclusion & perspectives", "Livrables",
]

def load_json(name):
    path = REPORTS_DIR / name
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return None

def load_tsv(name, columns):
    path = REPORTS_DIR / name
    if not path.exists():
        return None
    try:
        return pd.read_csv(path, sep="\t", header=None, names=columns)
    except (OSError, pd.errors.ParserError, UnicodeDecodeError):
        return None

def show_file(relative_path, language="python"):
    path = BASE_DIR / relative_path
    if path.exists():
        st.code(path.read_text(encoding="utf-8"), language=language)
    else:
        st.caption(f"Fichier non disponible : {relative_path}")

with st.sidebar:
    st.markdown("## 🎓 Big Data et NoSQL")
    st.caption("RAPPORT ACADÉMIQUE · ISMAGI")
    st.divider()
    page = st.radio("Navigation", PAGES)
    st.divider()
    st.caption("Analyse des collisions routières à New York")
    st.caption("NYC Open Data · Dataset h9gi-nx95")

st.markdown('<div class="report-kicker">Rapport de projet · Module Big Data et NoSQL</div>', unsafe_allow_html=True)
st.title(page)

if page == "Présentation du projet":
    st.markdown('<p class="report-lead">Analyse des collisions routières à New York à partir du jeu de données officiel <strong>Motor Vehicle Collisions – Crashes</strong>. Le projet couvre la préparation des données, leur stockage distribué avec HDFS, les traitements Hadoop Streaming et l’exploitation des résultats dans MongoDB.</p>', unsafe_allow_html=True)
    st.subheader("Contexte et problématique")
    st.write("Les données de collisions routières comportent des informations temporelles, géographiques et des indicateurs de gravité. La problématique consiste à préparer un volume important de données, effectuer des traitements distribués et comparer les collisions ainsi que leurs conséquences entre les boroughs de New York.")
    st.subheader("Objectifs")
    for item in [
        "Préparer les données et évaluer leur qualité.",
        "Stocker le fichier préparé dans HDFS et examiner les blocs et la réplication.",
        "Appliquer WordCount aux facteurs contributifs déclarés.",
        "Réaliser deux traitements Hadoop Streaming avec deux Mappers et un Reducer partagé.",
        "Importer les agrégats dans MongoDB, créer un index et exécuter des requêtes.",
        "Présenter les résultats, les limites et les livrables dans un rapport interactif.",
    ]:
        st.markdown(f"- {item}")
    summary = load_json("before_after_summary.json") or {}
    c1, c2, c3 = st.columns(3)
    c1.metric("Période observée", "Juillet 2012 – Décembre 2026")
    c2.metric("Lignes nettoyées", f"{summary.get('cleaned_rows', 2312315):,}".replace(",", " "))
    c3.metric("Colonnes nettoyées", 36)
    st.info("La date maximale observée est le 10 décembre 2026 : décembre 2026 est un mois partiel.")
    st.subheader("Technologies")
    st.markdown("**Python · Pandas · Matplotlib · Hadoop 3.5.0 · HDFS · Hadoop Streaming · MongoDB 8.0 · PyMongo · Streamlit**")

elif page == "Dataset & préparation des données":
    st.write("Cette étape présente la source, la structure du fichier et les contrôles réalisés avant les traitements distribués. Le fichier brut est conservé séparément du fichier nettoyé.")
    st.subheader("Source et périmètre")
    st.markdown("- **Source :** NYC Open Data – Motor Vehicle Collisions - Crashes (NYPD).\n- **Identifiant :** h9gi-nx95.\n- **Format :** CSV.\n- **Période :** du 1er juillet 2012 au 10 décembre 2026.\n- **Unité d’observation :** un enregistrement de collision.")
    st.markdown("[Consulter la fiche officielle du dataset](https://data.cityofnewyork.us/Public-Safety/Motor-Vehicle-Collisions-Crashes/h9gi-nx95/about_data)")
    summary = load_json("before_after_summary.json")
    quality = load_json("data_quality.json")
    if summary:
        st.subheader("Comparaison avant / après nettoyage")
        cols = st.columns(4)
        cols[0].metric("Lignes brutes", f"{summary['raw_rows']:,}".replace(",", " "))
        cols[1].metric("Lignes nettoyées", f"{summary['cleaned_rows']:,}".replace(",", " "))
        cols[2].metric("Variation nette", summary["rows_removed_net"])
        cols[3].metric("Lignes conservées", f"{summary['rows_retained_percent']:.1f}%")
        st.write(f"Le fichier brut contient {summary['raw_columns']} colonnes et le fichier préparé {summary['cleaned_columns']} colonnes. La comparaison des valeurs manquantes porte uniquement sur les {summary['common_columns_compared']} colonnes communes ; les variables dérivées sont exclues.")
        a, b = st.columns(2)
        a.metric("Valeurs manquantes avant", f"{summary['raw_missing_values_total']:,}".replace(",", " "))
        b.metric("Valeurs manquantes après", f"{summary['cleaned_missing_values_total']:,}".replace(",", " "))
        st.caption("Le nombre net de lignes est inchangé. Certaines valeurs numériques manquantes ont été corrigées sans suppression de lignes.")
    if quality:
        st.subheader("Contrôles de qualité")
        q1, q2, q3 = st.columns(3)
        q1.metric("Identifiants dupliqués", quality.get("duplicate_collision_ids", 0))
        q2.metric("Coordonnées manquantes / hors zone", f"{quality.get('missing_or_out_of_nyc_coordinates', 0):,}".replace(",", " "))
        q3.metric("Colonnes", quality.get("columns", 36))
        st.write(f"Dates observées : **{quality.get('date_min')}** au **{quality.get('date_max')}**.")
        missing = quality.get("missing_values", {})
        if missing:
            mdf = pd.DataFrame([{"Champ": k, "Valeurs manquantes": v} for k, v in missing.items()]).sort_values("Valeurs manquantes", ascending=False)
            st.markdown("**Champs présentant le plus de valeurs manquantes**")
            st.dataframe(mdf.head(15), hide_index=True, use_container_width=True)
            st.bar_chart(mdf.head(12).set_index("Champ"))
    st.subheader("Méthode et décisions de préparation")
    st.markdown("- Conservation du fichier brut et production d’un fichier nettoyé distinct.\n- Conversion des champs numériques de comptage en valeurs numériques.\n- Normalisation des séparateurs décimaux avant conversion des coordonnées.\n- Recensement des valeurs géographiques et descriptives manquantes sans inventer de valeurs.\n- Contrôle des doublons à partir de l’identifiant de collision.")
    detail = REPORTS_DIR / "missing_values_by_column_before_after.csv"
    if detail.exists():
        with st.expander("Détail des valeurs manquantes par colonne"):
            st.dataframe(pd.read_csv(detail), hide_index=True, use_container_width=True)
    with st.expander("Commandes de préparation et de contrôle"):
        st.code("python scripts/01_inspect.py\npython scripts/02_clean.py", language="bash")
        st.caption("Les commandes seront ajustées aux noms définitifs des scripts du dépôt et accompagnées des sorties réelles dans la version finale.")

elif page == "Architecture Hadoop & HDFS":
    st.markdown("- **Hadoop :** 3.5.0\n- **Système :** Ubuntu Server 24.04.5 LTS, ARM64\n- **Java :** OpenJDK 17\n- **Chemin HDFS :** /nyc-road-safety/input/collisions_clean.csv\n- **Taille :** 599 612 514 octets\n- **Taille de bloc :** 128 MiB\n- **Nombre de blocs :** 5\n- **Facteur de réplication :** 1\n- **DataNodes :** 1")
    st.info("Avec un seul DataNode, HDFS ne peut pas placer plusieurs répliques d’un bloc sur des nœuds distincts. Le facteur de réplication 1 correspond à la topologie utilisée.")
    st.subheader("Commandes HDFS")
    st.code("hdfs dfs -mkdir -p /nyc-road-safety/input\nhdfs dfs -put -f collisions_clean.csv /nyc-road-safety/input/\nhdfs dfs -ls -h /nyc-road-safety/input\nhdfs fsck /nyc-road-safety/input/collisions_clean.csv -files -blocks -locations", language="bash")
    st.caption("Les captures de la sortie fsck et de l’interface NameNode seront ajoutées aux preuves du rapport.")

elif page == "WordCount":
    st.write("WordCount a été appliqué au premier facteur contributif déclaré, après extraction de ce champ depuis le fichier préparé.")
    path = REPORTS_DIR / "wordcount" / "factors_wordcount_sorted.txt"
    if path.exists():
        wc = pd.read_csv(path, sep="\t", header=None, names=["Facteur contributif", "Occurrences"])
        st.subheader("Facteurs les plus fréquents")
        st.dataframe(wc.head(20), hide_index=True, use_container_width=True)
        st.bar_chart(wc.head(15).set_index("Facteur contributif"))
    st.caption("Les variantes orthographiques et de casse sont conservées telles qu’elles apparaissent dans les données.")
    st.subheader("Fichiers de résultats")
    st.code("reports/wordcount/factors_wordcount_unsorted.txt\nreports/wordcount/factors_wordcount_sorted.txt\nreports/wordcount/wordcount_top20_factors.png", language="text")

elif page == "Hadoop Streaming":
    st.write("Deux traitements ont été exécutés sur le fichier CSV stocké dans HDFS. Les Mappers émettent des clés composites et le même Reducer agrège les valeurs.")
    collisions = load_tsv("streaming/collisions_by_borough.tsv", ["Borough", "Indicateur", "Valeur"])
    impacts = load_tsv("streaming/injuries_by_borough.tsv", ["Borough", "Indicateur", "Valeur"])
    if collisions is not None:
        st.subheader("Job 1 — Collisions par borough")
        st.dataframe(collisions, hide_index=True, use_container_width=True)
        st.bar_chart(collisions.set_index("Borough")["Valeur"])
    if impacts is not None:
        st.subheader("Job 2 — Blessés et décès par borough")
        pivot = impacts.pivot(index="Borough", columns="Indicateur", values="Valeur").reset_index()
        st.dataframe(pivot, hide_index=True, use_container_width=True)
        st.bar_chart(pivot.set_index("Borough")[["injured", "killed"]])
    st.subheader("Codes sources exécutés")
    for title, path in [("Mapper — collisions", "mapper/mapper_collisions.py"), ("Mapper — blessés et décès", "mapper/mapper_injuries.py"), ("Reducer partagé", "reducer/reducer.py")]:
        st.markdown(f"**{title}**")
        show_file(path)
    st.write("Les agrégats par borough ont été comparés aux résultats de référence calculés avec Pandas ; les valeurs concordent.")
    st.caption("Résultats : reports/streaming/collisions_by_borough.tsv et reports/streaming/injuries_by_borough.tsv.")

elif page == "MongoDB & NoSQL":
    st.write("Les résultats agrégés sont stockés dans MongoDB sous forme de documents, un document par borough.")
    st.markdown("**Base :** nyc_road_safety  \n**Collection :** borough_statistics")
    st.code('{\n  "borough": "BROOKLYN",\n  "collisions": 524897,\n  "injured": 192209,\n  "killed": 784\n}', language="json")
    st.subheader("Script d’importation PyMongo")
    show_file("scripts/import_mongodb.py")
    st.subheader("Requête et index")
    show_file("reports/mongodb/queries.js", "javascript")
    result = REPORTS_DIR / "mongodb" / "query_result.json"
    if result.exists():
        st.subheader("Classement par nombre de blessés")
        st.code(result.read_text(encoding="utf-8"), language="json")
    st.write("Un index unique sur le champ borough garantit l’unicité du document par borough.")

elif page == "Résultats & indicateurs":
    st.write("Cette section intègre le tableau de bord initial directement au rapport. Les mesures proviennent de la collection MongoDB borough_statistics.")
    st.info("Périmètre : collisions associées à un borough renseigné. Les lignes sans borough sont ignorées par les Mappers et ne figurent donc pas dans ces agrégats.")
    uri = os.getenv("MONGODB_URI", "mongodb://127.0.0.1:27017/")
    try:
        @st.cache_data(ttl=60)
        def get_documents(connection_uri):
            client = MongoClient(connection_uri, serverSelectionTimeoutMS=3000)
            client.admin.command("ping")
            docs = list(client["nyc_road_safety"]["borough_statistics"].find({}, {"_id": 0}).sort("borough", 1))
            client.close()
            return docs
        docs = get_documents(uri)
        if docs:
            df = pd.DataFrame(docs)
            accidents, injured, killed = int(df.collisions.sum()), int(df.injured.sum()), int(df.killed.sum())
            injury_rate = injured / accidents * 100 if accidents else 0
            fatality_rate = killed / accidents * 100 if accidents else 0
            st.subheader("Indicateurs clés")
            k = st.columns(5)
            k[0].metric("Collisions", f"{accidents:,}".replace(",", " "))
            k[1].metric("Personnes blessées", f"{injured:,}".replace(",", " "))
            k[2].metric("Personnes décédées", f"{killed:,}".replace(",", " "))
            k[3].metric("Taux de blessés", f"{injury_rate:.2f}%")
            k[4].metric("Taux de décès", f"{fatality_rate:.3f}%")
            st.caption("Taux = nombre de personnes blessées ou décédées divisé par le nombre de collisions agrégées, multiplié par 100.")
            left, right = st.columns(2)
            with left:
                st.markdown("**Collisions par borough**")
                st.bar_chart(df.set_index("borough")["collisions"])
            with right:
                st.markdown("**Personnes blessées par borough**")
                st.bar_chart(df.set_index("borough")["injured"])
            st.markdown("**Personnes décédées par borough**")
            st.bar_chart(df.set_index("borough")["killed"])
            with st.expander("Tableau détaillé des agrégats MongoDB"):
                st.dataframe(df, hide_index=True, use_container_width=True)
        else:
            st.warning("Aucun document trouvé dans MongoDB.")
    except (PyMongoError, KeyError, ValueError) as exc:
        st.error("Connexion à MongoDB impossible ou structure des documents inattendue.")
        st.code(str(exc))

elif page == "Conclusion & perspectives":
    st.subheader("Bilan")
    st.write("Le projet met en place une chaîne allant de la préparation des données jusqu’à leur agrégation distribuée et leur exploitation dans une base NoSQL.")
    st.subheader("Limites")
    for item in [
        "Un seul DataNode est disponible ; la tolérance aux pannes par réplication entre nœuds n’a pas été expérimentée.",
        "Les traitements par borough excluent les enregistrements dont le borough est absent.",
        "Les facteurs contributifs sont des déclarations enregistrées et ne constituent pas nécessairement une causalité établie.",
        "Les données peuvent être révisées et décembre 2026 est une période partielle.",
        "Les nombres bruts ne sont pas normalisés par le trafic, la population ou l’exposition au risque.",
    ]:
        st.markdown(f"- {item}")
    st.subheader("Perspectives")
    st.write("Ajouter des taux rapportés au volume de circulation, approfondir l’analyse temporelle et déployer Hadoop sur plusieurs DataNodes afin d’évaluer la réplication et la tolérance aux pannes.")

elif page == "Livrables":
    st.write("Les fichiers définitifs seront téléchargeables directement depuis cette rubrique.")
    for label, path in [
        ("Rapport académique (PDF)", REPORTS_DIR / "livrables" / "rapport_big_data_nosql.pdf"),
        ("Archive complète du projet (ZIP)", REPORTS_DIR / "livrables" / "EFM_BigData_Nom_Prenom.zip"),
    ]:
        if path.exists():
            st.download_button(label, path.read_bytes(), file_name=path.name)
        else:
            st.caption(f"En attente de génération : {path.relative_to(BASE_DIR)}")

st.divider()
st.caption("Rapport académique · Module Big Data et NoSQL · NYC Open Data – Motor Vehicle Collisions - Crashes (h9gi-nx95)")
