# NYC Road Safety Analysis

Analyse des collisions routières à New York à partir du dataset officiel **Motor Vehicle Collisions - Crashes** (NYPD / NYC Open Data), avec une chaîne Python de préparation, contrôle qualité, analyse exploratoire et visualisation. La suite du projet intégrera Hadoop Streaming et MongoDB.

## Dataset

- Source : [NYC Open Data – Motor Vehicle Collisions - Crashes](https://data.cityofnewyork.us/Public-Safety/Motor-Vehicle-Collisions-Crashes/h9gi-nx95/about_data)
- Dataset ID : `h9gi-nx95`
- Une ligne représente un événement de collision.
- Les données sont préliminaires et peuvent être modifiées par le NYPD. Elles concernent les collisions déclarées à la police; elles ne représentent donc pas nécessairement tous les incidents routiers.

## Placer le dataset téléchargé

Le pipeline utilise directement le fichier CSV téléchargé. Place-le exactement ici :

```text
data/
└── raw/
    └── dataset.csv
```

Le fichier de données reste local et n'est pas envoyé sur GitHub (il est ignoré par `.gitignore`).

## Architecture

```text
nyc-road-safety-bigdata/
├── config/                 # Configuration
├── src/
│   ├── collect.py          # Collecte API optionnelle
│   ├── clean.py            # Lecture du CSV local, nettoyage et variables dérivées
│   ├── quality.py          # Rapport de qualité
│   ├── analysis.py         # KPIs et agrégations
│   └── visualize.py        # Graphiques et carte HTML
├── app/dashboard.py        # Dashboard Streamlit
├── scripts/run_pipeline.py # Pipeline sur le CSV local
├── data/raw/dataset.csv    # Dataset local (non versionné)
├── data/processed/         # Données préparées (non versionnées)
└── reports/                # Résultats locaux (non versionnés)
```

## Installation (Windows PowerShell)

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Exécution

Après avoir placé `dataset.csv` dans `data/raw/` :

```powershell
python scripts/run_pipeline.py
```

Le pipeline lit le fichier local, puis exécute le nettoyage, le contrôle qualité, le calcul des KPIs et les visualisations. Il ne relance pas le téléchargement depuis l'API.

Pour lancer le dashboard après l'exécution :

```powershell
streamlit run app/dashboard.py
```

La collecte API reste disponible séparément si nécessaire :

```powershell
python -m src.collect
```

## KPIs prévus

- Nombre de collisions
- Personnes blessées et tuées
- Piétons et cyclistes blessés/tués
- Collisions par borough, rue, heure, jour et mois
- Facteurs contributifs déclarés
- Score de priorité exploratoire par borough

Le score de priorité est un indicateur pédagogique configurable, pas un indice officiel de sécurité routière.

## Limites méthodologiques

- Les valeurs manquantes (notamment borough et coordonnées) sont conservées/identifiées; elles ne sont pas inventées.
- Un facteur contributif déclaré n'est pas nécessairement une cause unique ou définitivement établie.
- Les données sont préliminaires et peuvent être révisées.
- Les comparaisons géographiques basées sur les nombres bruts ne tiennent pas compte du trafic, de la population ou de l'exposition au risque.

## Prochaine étape

Après validation de cette chaîne Python et des KPIs, les données préparées et les agrégats seront adaptés à Hadoop Streaming et MongoDB.
