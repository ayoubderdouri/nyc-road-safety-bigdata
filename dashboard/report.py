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
    st.image("https://ismagi.ma/wp-content/uploads/2022/09/Vmain-header-logo-ismagi1-21.png", width=190)
    st.markdown("## 🎓 Big Data et NoSQL")
    st.caption("Rapport de projet · Module Big Data et NoSQL")
    st.divider()
    page = st.radio("Navigation", PAGES)
    st.divider()
    st.caption("Analyse des collisions routières à New York")
    st.caption("NYC Open Data · Dataset h9gi-nx95")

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
    st.subheader("Technologies")
    st.markdown("**Python · Pandas · Matplotlib · Hadoop 3.5.0 · HDFS · Hadoop Streaming · MongoDB 8.0 · PyMongo · Streamlit**")

elif page == "Dataset & préparation des données":
    st.write("Cette section documente la source, la préparation du fichier et les contrôles qualité effectués avant les traitements Hadoop.")

    st.subheader("1. Source et description des données")
    st.markdown("""
    - **Source :** NYC Open Data — *Motor Vehicle Collisions - Crashes* (données déclarées au NYPD).
    - **Identifiant du jeu de données :** `h9gi-nx95`.
    - **Format d'origine :** CSV.
    - **Unité d'observation :** un enregistrement correspond à une collision déclarée.
    - **Période observée dans le fichier préparé :** du 1er juillet 2012 au 10 décembre 2026.
    - **Fichier brut :** `data/raw/dataset.csv`.
    - **Fichier nettoyé :** `data/processed/collisions_clean.csv`.
    """)
    st.markdown("[Fiche officielle du jeu de données](https://data.cityofnewyork.us/Public-Safety/Motor-Vehicle-Collisions-Crashes/h9gi-nx95/about_data)")
    st.markdown("**Principaux champs utilisés :** identifiant et date/heure de collision, borough, code postal, coordonnées géographiques, nombres de personnes blessées ou décédées, facteurs contributifs et types de véhicules.")

    summary = load_json("before_after_summary.json")
    quality = load_json("data_quality.json")

    st.subheader("2. Séparation des fichiers et volume")
    if summary:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Lignes avant", f"{summary['raw_rows']:,}".replace(",", " "))
        c2.metric("Lignes après", f"{summary['cleaned_rows']:,}".replace(",", " "))
        c3.metric("Colonnes avant", summary["raw_columns"])
        c4.metric("Colonnes après", summary["cleaned_columns"])
        st.write(f"Le fichier préparé conserve {summary['rows_retained_percent']:.2f} % des lignes selon la comparaison des effectifs. Le nombre net de lignes supprimées est de {summary['rows_removed_net']:,}.")
        st.caption(f"La comparaison des valeurs manquantes porte sur {summary['common_columns_compared']} colonnes communes aux deux fichiers ; les colonnes dérivées du nettoyage ne sont pas incluses.")
    else:
        st.warning("Le fichier reports/before_after_summary.json est absent.")

    st.subheader("3. Méthode de nettoyage et décisions")
    st.markdown("""
    Le script de préparation applique les opérations suivantes :
    1. Normalisation des noms de colonnes (minuscules, espaces et caractères spéciaux remplacés par des tirets bas).
    2. Conservation de `collision_id` comme texte afin d'éviter une perte de précision.
    3. Normalisation du séparateur décimal des coordonnées, puis conversion des champs numériques.
    4. Conversion de `crash_date` en date ; nettoyage des chaînes et transformation des chaînes vides en valeurs manquantes.
    5. Suppression des doublons sur `collision_id`, puis exclusion des lignes sans identifiant ou sans date valide.
    6. Création de variables dérivées : année, mois, année-mois, jour de la semaine, heure, indicateur de blessure/décès et score de gravité.
    7. Pour les huit champs de comptage des personnes impliquées, les valeurs manquantes sont remplacées par zéro et les valeurs négatives sont ramenées à zéro.
    """)
    st.warning("Décision méthodologique à signaler : remplacer une valeur de comptage manquante par zéro suppose qu'aucune personne n'a été déclarée blessée ou décédée. Cette hypothèse facilite les agrégations, mais peut sous-estimer les nombres si la donnée était réellement inconnue. Elle doit donc être mentionnée comme limite.")
    
    st.subheader("4. Vérification des doublons, valeurs manquantes et valeurs atypiques")
    if quality:
        q1, q2, q3 = st.columns(3)
        q1.metric("Doublons d'identifiant après nettoyage", quality.get("duplicate_collision_ids", 0))
        q2.metric("Valeurs manquantes de borough", f"{quality.get('missing_values', {}).get('borough', 0):,}".replace(",", " "))
        q3.metric("Coordonnées manquantes ou hors zone", f"{quality.get('missing_or_out_of_nyc_coordinates', 0):,}".replace(",", " "))
        st.write(f"Les dates valides s'étendent du **{quality.get('date_min')}** au **{quality.get('date_max')}**.")
        st.caption("Le contrôle géographique considère comme hors zone les coordonnées en dehors des bornes latitude 40,4–41,0 et longitude -74,3–-73,6. Le compteur présenté regroupe les coordonnées manquantes et celles hors de ces bornes.")
        missing = quality.get("missing_values", {})
        if missing:
            mdf = pd.DataFrame([{"Champ": k, "Valeurs manquantes": v} for k, v in missing.items()]).sort_values("Valeurs manquantes", ascending=False)
            st.markdown("**Champs avec le plus de valeurs manquantes après préparation**")
            st.dataframe(mdf.head(15), hide_index=True, use_container_width=True)
            st.bar_chart(mdf.head(12).set_index("Champ"))
    else:
        st.warning("Le fichier reports/data_quality.json est absent.")

    if summary:
        st.markdown("**Comparaison globale des valeurs manquantes (colonnes communes)**")
        a, b = st.columns(2)
        a.metric("Avant", f"{summary['raw_missing_values_total']:,}".replace(",", " "))
        b.metric("Après", f"{summary['cleaned_missing_values_total']:,}".replace(",", " "))
        st.caption("Les valeurs manquantes diminuent de 49 au total, sans changement net du nombre de lignes.")

    st.subheader("5. Comparaison avant / après avec Matplotlib")
    charts = [
        ("Nombre de lignes avant et après nettoyage", "comparison_rows_before_after.png"),
        ("Valeurs manquantes par colonne — 25 principales", "comparison_missing_values_before_after.png"),
        ("Total des valeurs manquantes — colonnes communes", "comparison_missing_totals_before_after.png"),
    ]
    for caption, filename in charts:
        chart_path = REPORTS_DIR / filename
        if chart_path.exists():
            st.image(str(chart_path), caption=caption, use_container_width=True)
        else:
            st.warning(f"Graphique Matplotlib absent : reports/{filename}")

    with st.expander("Consulter le code réel de préparation et de contrôle"):
        st.markdown("**src/clean.py — nettoyage et création du fichier préparé**")
        show_file("src/clean.py")
        st.markdown("**src/quality.py — contrôle qualité**")
        show_file("src/quality.py")
        st.markdown("**src/comparison.py — comparaison Matplotlib avant/après**")
        show_file("src/comparison.py")
    with st.expander("Commandes correspondant aux scripts du projet"):
        st.code("python -m src.clean\npython -m src.quality\npython -m src.comparison", language="bash")
        st.caption("Ces commandes exécutent respectivement le nettoyage, le rapport qualité et la comparaison. Le fichier brut reste séparé du fichier nettoyé.")

elif page == "Architecture Hadoop & HDFS":
    st.write("Cette section présente le stockage du fichier nettoyé dans HDFS et les vérifications réalisées sur les blocs, leur taille, leur réplication et leur emplacement physique.")

    st.subheader("1. Configuration du cluster")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Version Hadoop", "3.5.0")
    c2.metric("DataNodes actifs", "1")
    c3.metric("Facteur de réplication", "1")
    c4.metric("État HDFS", "HEALTHY")
    st.markdown("""
    - **Système serveur :** Ubuntu 24.04.5 LTS — ARM64.
    - **Java :** OpenJDK 17.
    - **NameNode :** actif ; interface Web sur le port 9870.
    - **DataNode :** `127.0.0.1:9002`.
    - **Chemin HDFS du dataset :** `/nyc-road-safety/input/collisions_clean.csv`.
    """)

    st.subheader("2. Fichier stocké dans HDFS")
    c1, c2, c3 = st.columns(3)
    c1.metric("Taille exacte", "599 612 514 octets")
    c2.metric("Taille affichée par HDFS", "571,8 MiB")
    c3.metric("Nombre de blocs", "5")
    st.code("""hdfs dfs -mkdir -p /nyc-road-safety/input
hdfs dfs -put -f data/processed/collisions_clean.csv /nyc-road-safety/input/
hdfs dfs -ls -h /nyc-road-safety/input/""", language="bash")
    st.caption("Le fichier est stocké sous le chemin HDFS indiqué ci-dessus. La taille lisible affichée par la commande ls est 571,8 MiB.")

    st.subheader("3. Vérification de la taille des blocs et de la réplication")
    st.code("""hdfs getconf -confKey dfs.blocksize
hdfs getconf -confKey dfs.replication
hdfs fsck /nyc-road-safety/input/collisions_clean.csv -files -blocks -locations""", language="bash")
    block_data = pd.DataFrame([
        {"Bloc": "blk_1073741841_1017", "Taille (octets)": 134217728, "Emplacement": "127.0.0.1:9002", "Type stockage": "DISK", "Répliques actives": 1},
        {"Bloc": "blk_1073741842_1018", "Taille (octets)": 134217728, "Emplacement": "127.0.0.1:9002", "Type stockage": "DISK", "Répliques actives": 1},
        {"Bloc": "blk_1073741843_1019", "Taille (octets)": 134217728, "Emplacement": "127.0.0.1:9002", "Type stockage": "DISK", "Répliques actives": 1},
        {"Bloc": "blk_1073741844_1020", "Taille (octets)": 134217728, "Emplacement": "127.0.0.1:9002", "Type stockage": "DISK", "Répliques actives": 1},
        {"Bloc": "blk_1073741845_1021", "Taille (octets)": 62741602, "Emplacement": "127.0.0.1:9002", "Type stockage": "DISK", "Répliques actives": 1},
    ])
    st.markdown("La configuration retournée par Hadoop est : `dfs.blocksize = 134217728` octets (128 MiB) et `dfs.replication = 1`.")
    st.dataframe(block_data, hide_index=True, use_container_width=True)
    st.caption("Les quatre premiers blocs ont chacun 128 MiB. Le cinquième bloc contient les 62 741 602 octets restants. Chaque bloc possède une seule réplique, stockée sur le DataNode 127.0.0.1:9002, sur disque (DISK).")
    
    st.subheader("4. État du système de fichiers")
    h1, h2, h3 = st.columns(3)
    h1.metric("Blocs manquants", "0")
    h2.metric("Blocs corrompus", "0")
    h3.metric("Racks / DataNodes", "1 / 1")
    st.success("Résultat de la vérification fsck : HEALTHY. Les cinq blocs sont présents et disposent chacun d'une réplique active.")
    st.markdown("""
    **Pourquoi une réplication supérieure à 1 n'a-t-elle pas été utilisée ?**

    Le cluster de ce projet ne comporte qu'un seul DataNode. HDFS ne peut donc pas placer plusieurs copies indépendantes d'un même bloc sur des machines distinctes. Le facteur 1 correspond à la topologie réellement disponible ; il ne permet pas de démontrer la tolérance à la panne d'un DataNode.
    """)

    st.subheader("6. Bilan HDFS")
    st.write("Le fichier nettoyé de 599 612 514 octets a été transféré dans HDFS et réparti en cinq blocs. La vérification fsck confirme que les cinq blocs sont disponibles, sans bloc manquant ni corrompu. La réplication reste limitée à une copie par bloc en raison de la présence d'un seul DataNode.")

elif page == "WordCount":
    st.write("Le traitement WordCount a été réalisé en deux étapes : un script Python a d'abord extrait le champ pertinent du CSV nettoyé dans un fichier texte (une valeur par ligne), puis l'exemple WordCount de Hadoop a calculé la fréquence de chaque valeur.")
    st.subheader("1. Extraction du champ avec Python")
    st.write("Le script lit le fichier nettoyé avec `csv.DictReader`, récupère `contributing_factor_vehicle_1`, ignore les valeurs vides, `nan` et `Unspecified`, puis remplace les espaces par des tirets bas. Le fichier texte obtenu est `factors.txt`.")
    st.code("""import csv

input_csv = "/home/ayoub/hadoop/collisions_clean.csv"
output_txt = "/home/ayoub/hadoop/streaming/factors.txt"
field = "contributing_factor_vehicle_1"

with open(input_csv, "r", encoding="utf-8-sig", newline="") as source, \\
     open(output_txt, "w", encoding="utf-8") as target:
    reader = csv.DictReader(source)

    for row in reader:
        value = (row.get(field) or "").strip()

        if not value or value.lower() in {"nan", "unspecified"}:
            continue

        target.write(value.replace(" ", "_") + "\\n")

print(f"Fichier généré : {output_txt}")""", language="python")
    st.caption("Ce code présente l'étape d'extraction Python effectuée avant Hadoop. Le fichier texte contient une valeur par ligne afin que le programme WordCount puisse compter les occurrences.")

    st.subheader("2. Dépôt du fichier extrait dans HDFS")
    st.code("""hdfs dfs -mkdir -p /nyc-road-safety/factors/input
hdfs dfs -put -f ~/hadoop/streaming/factors.txt /nyc-road-safety/factors/input/
hdfs dfs -ls -h /nyc-road-safety/factors/input/""", language="bash")

    st.subheader("3. Exécution du WordCount avec Hadoop")
    st.code("""hadoop jar "$HADOOP_HOME/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.5.0.jar" \\
  wordcount \\
  /nyc-road-safety/factors/input \\
  /nyc-road-safety/factors/output

hdfs dfs -cat /nyc-road-safety/factors/output/part-r-00000""", language="bash")
    st.write("Hadoop lit le fichier texte dans HDFS, compte les occurrences de chaque facteur et écrit le résultat dans `part-r-00000`.")

    st.subheader("4. Récupération, tri et visualisation")
    st.code("""hdfs dfs -get /nyc-road-safety/factors/output/part-r-00000 \\
  reports/wordcount/factors_wordcount_unsorted.txt

sort -k2,2nr reports/wordcount/factors_wordcount_unsorted.txt \\
  > reports/wordcount/factors_wordcount_sorted.txt

python scripts/plot_wordcount.py""", language="bash")
    st.write("Le fichier brut récupéré depuis HDFS est conservé comme sortie non triée. La commande `sort -k2,2nr` trie ensuite les lignes selon la deuxième colonne (fréquence numérique) en ordre décroissant. Le script Matplotlib produit le graphique du Top 20.")

    path = REPORTS_DIR / "wordcount" / "factors_wordcount_sorted.txt"
    if path.exists():
        wc = pd.read_csv(path, sep="\\t", header=None, names=["Facteur contributif", "Occurrences"])
        st.subheader("Résultats triés par fréquence")
        st.dataframe(wc.head(20), hide_index=True, use_container_width=True)
        st.bar_chart(wc.head(15).set_index("Facteur contributif"))
    else:
        st.warning("Le fichier trié WordCount est absent.")
    image_path = REPORTS_DIR / "wordcount" / "wordcount_top20_factors.png"
    if image_path.exists():
        st.image(str(image_path), caption="Top 20 des facteurs contributifs — Matplotlib", use_container_width=True)
    st.caption("Les libellés sont conservés tels qu'ils apparaissent dans la source : les variantes orthographiques et de casse ne sont pas fusionnées.")
    st.subheader("Fichiers de résultats")
    st.code("reports/wordcount/factors_wordcount_unsorted.txt\\nreports/wordcount/factors_wordcount_sorted.txt\\nreports/wordcount/wordcount_top20_factors.png", language="text")


elif page == "Hadoop Streaming":
    st.write("Deux traitements distribués ont été exécutés sur le fichier nettoyé stocké dans HDFS. Ils utilisent deux Mappers spécialisés et un seul Reducer partagé. Hadoop Streaming relie les scripts Python à MapReduce via les flux standard : le Mapper lit les lignes CSV depuis l'entrée standard et émet des couples clé/valeur ; le framework trie et regroupe les clés ; le Reducer additionne les valeurs d'une même clé.")

    st.subheader("1. Architecture et logique de traitement")
    st.markdown("""
    **Job 1 — Nombre de collisions par borough**
    - Le Mapper lit chaque ligne CSV avec `csv.reader`, ignore l'en-tête et les lignes incomplètes.
    - Il récupère le borough (3e colonne), le normalise en majuscules et ignore les boroughs vides.
    - Il émet la clé `BOROUGH|collisions` avec la valeur `1`.
    - Le Reducer additionne les valeurs et produit le nombre de collisions par borough.

    **Job 2 — Personnes blessées et décédées par borough**
    - Le Mapper récupère le borough, le nombre de personnes blessées (colonne 11) et le nombre de personnes décédées (colonne 12).
    - Il émet deux couples : `BOROUGH|injured\tvaleur` et `BOROUGH|killed\tvaleur`.
    - Le même Reducer partagé additionne séparément les valeurs de chaque indicateur.

    **Reducer partagé**
    - Lit les couples séparés par une tabulation.
    - Cumule les valeurs entières tant que la clé reste identique.
    - Produit trois colonnes : borough, indicateur et total.
    """)
    st.caption("Les indices des colonnes correspondent au CSV nettoyé : borough à l'index 2, personnes blessées à l'index 10 et personnes décédées à l'index 11 (indexation Python à partir de zéro).")

    st.subheader("2. Préparation des scripts")
    st.write("Les trois scripts Python sont présents dans le dépôt. Les options `-file` de Hadoop Streaming les distribuent aux tâches exécutées par YARN.")
    st.code("""chmod +x mapper/mapper_collisions.py
chmod +x mapper/mapper_injuries.py
chmod +x reducer/reducer.py

ls -l mapper/ reducer/""", language="bash")
    st.markdown("**Fichiers utilisés**")
    for title, path in [("Mapper — collisions", "mapper/mapper_collisions.py"), ("Mapper — blessés et décès", "mapper/mapper_injuries.py"), ("Reducer partagé", "reducer/reducer.py")]:
        st.markdown(f"**{title}**")
        show_file(path)

    st.subheader("3. Job 1 — Calcul des collisions par borough")
    st.write("Le résultat est écrit dans un répertoire HDFS dédié. Le répertoire de sortie doit être supprimé avant de relancer le job, car Hadoop refuse d'écraser un output existant.")
    st.code("""hdfs dfs -rm -r -f /nyc-road-safety/streaming/output/collisions

hadoop jar "$HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-3.5.0.jar" \\
  -input /nyc-road-safety/input/collisions_clean.csv \\
  -output /nyc-road-safety/streaming/output/collisions \\
  -mapper "python3 mapper_collisions.py" \\
  -reducer "python3 reducer.py" \\
  -file mapper/mapper_collisions.py \\
  -file reducer/reducer.py""", language="bash")
    st.markdown("**Lecture de la sortie HDFS**")
    st.code("hdfs dfs -cat /nyc-road-safety/streaming/output/collisions/part-00000", language="bash")
    collisions = load_tsv("streaming/collisions_by_borough.tsv", ["Borough", "Indicateur", "Valeur"])
    if collisions is not None:
        st.dataframe(collisions, hide_index=True, use_container_width=True)
        st.bar_chart(collisions.set_index("Borough")["Valeur"])

    st.subheader("4. Job 2 — Blessés et décès par borough")
    st.code("""hdfs dfs -rm -r -f /nyc-road-safety/streaming/output/injuries

hadoop jar "$HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-3.5.0.jar" \\
  -input /nyc-road-safety/input/collisions_clean.csv \\
  -output /nyc-road-safety/streaming/output/injuries \\
  -mapper "python3 mapper_injuries.py" \\
  -reducer "python3 reducer.py" \\
  -file mapper/mapper_injuries.py \\
  -file reducer/reducer.py""", language="bash")
    st.markdown("**Lecture de la sortie HDFS**")
    st.code("hdfs dfs -cat /nyc-road-safety/streaming/output/injuries/part-00000", language="bash")
    impacts = load_tsv("streaming/injuries_by_borough.tsv", ["Borough", "Indicateur", "Valeur"])
    if impacts is not None:
        pivot = impacts.pivot(index="Borough", columns="Indicateur", values="Valeur").reset_index()
        st.dataframe(pivot, hide_index=True, use_container_width=True)
        st.bar_chart(pivot.set_index("Borough")[["injured", "killed"]])

    st.subheader("5. Vérification des fichiers de sortie dans HDFS")
    st.write("Après chaque exécution, les résultats sont enregistrés dans un répertoire HDFS. La commande `-ls` permet de vérifier la présence des fichiers de sortie et de `_SUCCESS`, tandis que `-cat` affiche le contenu de la partition produite par le Reducer.")
    st.markdown("**Vérifier les deux répertoires de sortie**")
    st.code("""hdfs dfs -ls /nyc-road-safety/streaming/output
hdfs dfs -ls /nyc-road-safety/streaming/output/collisions
hdfs dfs -ls /nyc-road-safety/streaming/output/injuries""", language="bash")
    st.caption("La vérification réalisée a confirmé la présence des deux répertoires collisions et injuries. Chaque sortie contient le fichier de résultat part-00000 ainsi que le marqueur _SUCCESS, qui indique que le job Hadoop s'est terminé avec succès.")

    st.markdown("**Résultat réel — collisions par borough**")
    st.code("""hdfs dfs -cat /nyc-road-safety/streaming/output/collisions/part-00000

BRONX          collisions      244609
BROOKLYN       collisions      524897
MANHATTAN      collisions      358848
QUEENS         collisions      440635
STATEN ISLAND  collisions       68174""", language="text")

    st.markdown("**Résultat réel — personnes blessées et décédées**")
    st.code("""hdfs dfs -cat /nyc-road-safety/streaming/output/injuries/part-00000

BRONX          injured          90509
BRONX          killed             379
BROOKLYN       injured         192209
BROOKLYN       killed             784
MANHATTAN      injured          87088
MANHATTAN      killed             447
QUEENS         injured         148868
QUEENS         killed             672
STATEN ISLAND  injured          21331
STATEN ISLAND  killed             116""", language="text")
    st.caption("Les valeurs ci-dessus sont les sorties affichées par HDFS pour les fichiers part-00000 des deux traitements. Elles sont également reprises dans les fichiers TSV du dépôt et dans la section MongoDB.")

    st.subheader("6. Résultats et validation")
    st.write("Les deux jobs ont été exécutés avec succès sur le fichier complet. Les résultats ont été récupérés depuis HDFS, enregistrés dans les fichiers TSV du projet, puis comparés à un calcul de référence avec Pandas : les agrégats concordent.")
    st.markdown("**Job 1 — collisions**")
    st.code("""BRONX          244609
BROOKLYN       524897
MANHATTAN      358848
QUEENS         440635
STATEN ISLAND   68174""", language="text")
    st.markdown("**Job 2 — blessés et décès**")
    st.code("""BRONX          injured  90509
BRONX          killed     379
BROOKLYN       injured 192209
BROOKLYN       killed     784
MANHATTAN      injured  87088
MANHATTAN      killed     447
QUEENS         injured 148868
QUEENS         killed     672
STATEN ISLAND  injured  21331
STATEN ISLAND  killed     116""", language="text")

    st.subheader("6. Validation manuelle sur un petit échantillon")
    st.write("Un échantillon synthétique a également été envoyé aux Mappers puis au Reducer partagé. Les sorties obtenues correspondent aux résultats attendus calculés manuellement.")
    st.markdown("**Job collisions — sortie attendue et obtenue**")
    st.code("BRONX\\t1\\nBROOKLYN\\t2", language="text")
    st.markdown("**Job impacts — sortie attendue et obtenue**")
    st.code("BRONX\\tinjured\\t2\\nBRONX\\tkilled\\t0\\nBROOKLYN\\tinjured\\t3\\nBROOKLYN\\tkilled\\t1", language="text")

    st.subheader("7. Fichiers de résultats et visualisations")
    st.markdown("""
    - `reports/streaming/collisions_by_borough.tsv`
    - `reports/streaming/injuries_by_borough.tsv`
    - `reports/streaming/collisions_by_borough.png`
    - `reports/streaming/injuries_by_borough.png`
    - `reports/streaming/killed_by_borough.png`
    """)
    st.code("python scripts/plot_streaming.py", language="bash")
    for filename, caption in [
        ("collisions_by_borough.png", "Nombre de collisions par borough"),
        ("injuries_by_borough.png", "Nombre de personnes blessées par borough"),
        ("killed_by_borough.png", "Nombre de personnes décédées par borough"),
    ]:
        image_path = REPORTS_DIR / "streaming" / filename
        if image_path.exists():
            st.image(str(image_path), caption=caption, use_container_width=True)

elif page == "MongoDB & NoSQL":
    st.write("Les résultats des deux traitements Hadoop Streaming sont regroupés dans MongoDB : un document représente un borough de New York.")

    st.subheader("1. Installation de MongoDB avec Docker")
    st.write("MongoDB 8.0 a été déployé dans un conteneur Docker nommé `mongodb`. Les données sont conservées dans un volume Docker dédié (`mongodb_data`) et le port 27017 est publié uniquement sur l'interface locale du serveur.")
    st.code("""sudo docker run -d \\
  --name mongodb \\
  --restart unless-stopped \\
  -p 127.0.0.1:27017:27017 \\
  -v mongodb_data:/data/db \\
  mongo:8.0""", language="bash")
    st.markdown("**Vérification du conteneur**")
    st.code("""sudo docker ps --filter name=mongodb

CONTAINER IMAGE     STATUS       PORTS
mongodb   mongo:8.0  Up           127.0.0.1:27017->27017/tcp""", language="text")
    st.markdown("**Test de connexion MongoDB**")
    st.code("""sudo docker exec mongodb mongosh --quiet --eval 'db.runCommand({ ping: 1 })'

{ ok: 1 }""", language="bash")
    st.caption("Le volume mongodb_data permet de conserver les fichiers de la base au-delà du cycle de vie du conteneur. Le port n'est pas exposé publiquement : il est lié à 127.0.0.1.")

    st.subheader("2. Création de la base et de la collection avec mongosh")
    st.write("La session interactive mongosh a été ouverte directement dans le conteneur, puis la base et la collection de statistiques ont été sélectionnées/créées.")
    st.code("""sudo docker exec -it mongodb mongosh

use nyc_road_safety
db.createCollection("borough_statistics")
show collections""", language="bash")
    st.markdown("**Sortie obtenue**")
    st.code("""switched to db nyc_road_safety
{ ok: 1 }
borough_statistics""", language="text")
    st.markdown("**Base :** `nyc_road_safety`  \n**Collection :** `borough_statistics`  \n**Documents importés :** 5")

    st.subheader("3. Modèle documentaire")
    st.code('''{
  "_id": ObjectId("..."),
  "borough": "BROOKLYN",
  "collisions": 524897,
  "injured": 192209,
  "killed": 784
}''', language="javascript")
    st.markdown("""
    | Champ | Type BSON | Signification |
    |---|---|---|
    | `_id` | ObjectId | Identifiant unique généré automatiquement par MongoDB |
    | `borough` | String | Nom du borough ; clé métier du document |
    | `collisions` | Int32 / Int64 | Nombre de collisions agrégées |
    | `injured` | Int32 / Int64 | Nombre de personnes blessées |
    | `killed` | Int32 / Int64 | Nombre de personnes décédées |
    """)

    st.subheader("4. Importation des résultats Hadoop")
    st.write("Le script lit les deux fichiers TSV produits par Streaming, rapproche les indicateurs par borough, construit les cinq documents, puis les insère dans la collection.")
    show_file("scripts/import_mongodb.py")
    st.warning("Le script d'importation commence par vider la collection avec `delete_many({})` avant de réinsérer les cinq documents. Il s'agit donc d'un remplacement complet des données de cette collection à chaque exécution.")

    st.subheader("5. Vérification des documents avec mongosh")
    st.code("""docker exec mongodb mongosh nyc_road_safety
db.borough_statistics.find({}, {_id: 0}).sort({borough: 1}).pretty()""", language="javascript")
    st.markdown("**Sortie obtenue — cinq documents**")
    mongo_docs = pd.DataFrame([
        {"borough": "BRONX", "collisions": 244609, "injured": 90509, "killed": 379},
        {"borough": "BROOKLYN", "collisions": 524897, "injured": 192209, "killed": 784},
        {"borough": "MANHATTAN", "collisions": 358848, "injured": 87088, "killed": 447},
        {"borough": "QUEENS", "collisions": 440635, "injured": 148868, "killed": 672},
        {"borough": "STATEN ISLAND", "collisions": 68174, "injured": 21331, "killed": 116},
    ])
    st.dataframe(mongo_docs, hide_index=True, use_container_width=True)
    st.caption("Les identifiants _id générés automatiquement sont masqués dans ce tableau pour faciliter la lecture.")

    st.subheader("6. Requête de classement et index")
    st.markdown("**Classement par nombre de personnes blessées (ordre décroissant)**")
    st.code("""db.borough_statistics.find(
  {},
  {_id: 0, borough: 1, injured: 1}
).sort({injured: -1})""", language="javascript")
    st.markdown("**Sortie obtenue**")
    ranked = pd.DataFrame([
        {"borough": "BROOKLYN", "injured": 192209},
        {"borough": "QUEENS", "injured": 148868},
        {"borough": "BRONX", "injured": 90509},
        {"borough": "MANHATTAN", "injured": 87088},
        {"borough": "STATEN ISLAND", "injured": 21331},
    ])
    st.dataframe(ranked, hide_index=True, use_container_width=True)

    st.markdown("**Création de l'index unique sur borough**")
    st.code("""db.borough_statistics.createIndex({borough: 1}, {unique: true})""", language="javascript")
    st.markdown("**Résultat :** index `_id_` (automatique) et index `borough_1` avec `unique: true`.")
    show_file("reports/mongodb/queries.js", "javascript")
    st.write("L'index unique empêche l'insertion de plusieurs documents pour un même borough.")

    st.subheader("7. Vérification de cohérence avec Hadoop")
    st.write("Exemple : la valeur BROOKLYN / injured = 192 209 dans MongoDB est identique à la ligne BROOKLYN / injured = 192 209 du résultat Hadoop Streaming `injuries_by_borough.tsv`. Les cinq agrégats importés correspondent aux sorties Hadoop.")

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
            k[3].metric("Blessés / 100 collisions", f"{injury_rate:.2f}")
            k[4].metric("Décès / 100 collisions", f"{fatality_rate:.3f}")
            st.caption("Période commune aux cinq indicateurs : du 01/07/2012 au 10/12/2026. Les trois premiers sont des nombres de collisions ou de personnes ; les deux derniers sont des nombres de personnes pour 100 collisions, et non une probabilité individuelle.")
            st.subheader("Définition et méthode de calcul des cinq KPI")
            kpi_defs = pd.DataFrame([
                {"KPI": "Nombre de collisions", "Calcul": "Somme du champ collisions dans les 5 documents", "Unité": "collision", "Période": "01/07/2012–10/12/2026"},
                {"KPI": "Nombre de personnes blessées", "Calcul": "Somme du champ injured dans les 5 documents", "Unité": "personne", "Période": "01/07/2012–10/12/2026"},
                {"KPI": "Nombre de personnes décédées", "Calcul": "Somme du champ killed dans les 5 documents", "Unité": "personne", "Période": "01/07/2012–10/12/2026"},
                {"KPI": "Blessés pour 100 collisions", "Calcul": "(Somme injured / somme collisions) × 100", "Unité": "personnes blessées / 100 collisions", "Période": "01/07/2012–10/12/2026"},
                {"KPI": "Décès pour 100 collisions", "Calcul": "(Somme killed / somme collisions) × 100", "Unité": "personnes décédées / 100 collisions", "Période": "01/07/2012–10/12/2026"},
            ])
            st.dataframe(kpi_defs, hide_index=True, use_container_width=True)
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
