# NYC Road Safety Analysis

Analyse des collisions routières à New York à partir du dataset officiel **Motor Vehicle Collisions - Crashes** (NYPD / NYC Open Data), avec une première chaîne Python de collecte, préparation, contrôle qualité, analyse exploratoire et visualisation. La suite du projet intégrera Hadoop Streaming et MongoDB.

## Dataset

- Source : [NYC Open Data – Motor Vehicle Collisions - Crashes](https://data.cityofnewyork.us/Public-Safety/Motor-Vehicle-Collisions-Crashes/h9gi-nx95/about_data)
- Dataset ID : `h9gi-nx95`
- Une ligne représente un événement de collision.
- Les données sont préliminaires et peuvent être modifiées par le NYPD. Elles concernent les collisions déclarées à la police; elles ne représentent donc pas nécessairement tous les incidents routiers.

## Périmètre actuel

Par défaut, la collecte commence le **1er janvier 2020**. Cette date est configurable dans `.env`. Les champs sont sélectionnés explicitement afin de limiter le volume téléchargé.

## Architecture

```text
nyc-road-safety-bigdata/
├── config/                 # Configuration et champs source
├── src/
│   ├── collect.py          # API NYC Open Data + pagination/reprise
│   ├── clean.py            # Nettoyage et variables dérivées
│   ├── quality.py          # Rapport de qualité
│   ├── analysis.py         # KPIs et agrégations
│   └── visualize.py        # Graphiques et carte HTML
├── app/dashboard.py        # Dashboard Streamlit
├── scripts/run_pipeline.py # Exécution complète
├── data/                   # Données locales (ignorées par Git)
├── reports/                # Résultats locaux (ignorés par Git)
├── .env.example
└── requirements.txt
```

## Installation (Windows PowerShell)

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

## Exécution

Lancer toute la chaîne :

```powershell
python scripts/run_pipeline.py
```

Ou lancer les étapes séparément :

```powershell
python -m src.collect
python -m src.clean
python -m src.quality
python -m src.analysis
python -m src.visualize
streamlit run app/dashboard.py
```

Les fichiers sont créés localement dans `data/raw`, `data/processed` et `reports`. Ils ne sont pas versionnés.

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
