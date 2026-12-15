# NYC Road Safety Analysis

Analyse des collisions routières à New York à partir du dataset officiel **Motor Vehicle Collisions - Crashes** (NYPD / NYC Open Data), avec une chaîne Python de préparation, contrôle qualité, comparaison avant/après nettoyage, analyse exploratoire et visualisation. La suite du projet intégrera Hadoop Streaming et MongoDB.

## Dataset

- Source : [NYC Open Data – Motor Vehicle Collisions - Crashes](https://data.cityofnewyork.us/Public-Safety/Motor-Vehicle-Collisions-Crashes/h9gi-nx95/about_data)
- Dataset ID : `h9gi-nx95`
- Une ligne représente un événement de collision.
- Les données sont préliminaires et peuvent être modifiées par le NYPD. Elles concernent les collisions déclarées à la police; elles ne représentent donc pas nécessairement tous les incidents routiers.

## Placer le dataset téléchargé

Place le CSV brut ici : `data/raw/dataset.csv`. Le fichier brut et le fichier nettoyé restent locaux et ne sont pas envoyés sur GitHub.

## Architecture

- `src/clean.py` : nettoyage et variables dérivées.
- `src/quality.py` : rapport de qualité.
- `src/comparison.py` : comparaison avant/après nettoyage avec Matplotlib.
- `src/analysis.py` : KPIs et agrégations.
- `src/visualize.py` : graphiques d'analyse et carte HTML.
- `scripts/run_pipeline.py` : exécution complète du pipeline.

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

Le pipeline nettoie le CSV, génère le rapport qualité, compare les fichiers brut et nettoyé, calcule les KPIs et produit les visualisations. Il ne relance pas le téléchargement API.

La comparaison des valeurs manquantes porte uniquement sur les colonnes communes aux deux fichiers, après normalisation des noms. Les colonnes dérivées sont exclues. Le graphique des colonnes affiche les 25 colonnes ayant le plus de valeurs manquantes dans le fichier brut; le CSV contient le détail complet.

Résultats générés dans `reports/` :
- `before_after_summary.json` : résumé chiffré.
- `missing_values_by_column_before_after.csv` : détail complet des valeurs manquantes par colonne.
- `comparison_rows_before_after.png` : nombre de lignes avant/après.
- `comparison_missing_values_before_after.png` : valeurs manquantes par colonne (top 25).
- `comparison_missing_totals_before_after.png` : total des valeurs manquantes sur les colonnes communes.

Pour relancer uniquement cette comparaison, une fois le fichier nettoyé présent :

```powershell
python -m src.comparison
```

Pour lancer le dashboard :

```powershell
streamlit run app/dashboard.py
```

## Limites méthodologiques

- Les valeurs manquantes (notamment borough et coordonnées) sont conservées/identifiées; elles ne sont pas inventées.
- Un facteur contributif déclaré n'est pas nécessairement une cause unique ou définitivement établie.
- Les données sont préliminaires et peuvent être révisées.
- Les comparaisons géographiques basées sur les nombres bruts ne tiennent pas compte du trafic, de la population ou de l'exposition au risque.

## Prochaine étape

Après validation de cette chaîne Python et des KPIs, les données préparées et les agrégats seront adaptés à Hadoop Streaming et MongoDB.
