# Methodology

## Research question

Which parts of New York City and which time periods show the greatest concentration of reported motor-vehicle collisions and the most serious human consequences?

## Collection

- Source: NYC Open Data, dataset `h9gi-nx95`.
- Default start date: 2020-01-01 (configurable in `.env`).
- The collector selects a fixed list of 22 source fields.
- Pagination is based on the unique `collision_id` string, ordered ascending. A local checkpoint allows resuming after interruption.
- Raw records are stored unchanged in `data/raw/collisions_raw.csv`.

## Preparation

- Parse dates and numeric measures.
- Trim text values and normalize empty strings to missing values.
- Remove duplicate `collision_id` records.
- Exclude rows without a valid collision identifier or crash date.
- Derive year, month, year-month, weekday and hour.
- Missing person-count measures are treated as zero for aggregate calculations; this assumption should be stated in the report.
- Geographic records outside approximate NYC bounds are flagged for mapping/quality review, not silently rewritten.

## KPIs

- Total collisions.
- Persons injured / killed.
- Pedestrians, cyclists and motorists injured / killed.
- Collisions involving at least one injured or killed person.
- Collisions by borough, month, weekday and hour.
- Reported contributing factors and collision counts by street.

## Exploratory priority score

The first prototype uses:

`priority_score = collisions + 3 × injured + 10 × killed`

The weights are **project-defined exploratory weights**, not a NYPD or NYC official metric. They must be discussed and can be adjusted after reviewing the distribution. This score is not a risk rate: it does not account for traffic volume, population, road-user exposure or road length.

## Source limitations

The NYC Open Data description states that each row is a crash event and the table covers police-reported collisions. The MV-104AN report is required when a person is injured/killed or property damage reaches the stated reporting threshold. Data are preliminary and may be amended. Results must therefore be described as analysis of reported records, not all road incidents or final official fatality statistics.

## Outputs

- `reports/data_quality.json`
- KPI and dimension aggregate CSVs in `reports/`
- PNG charts and an HTML heatmap in `reports/`
- Streamlit dashboard in `app/dashboard.py`

## Hadoop handoff

After validating the Python outputs, we will define stable input schemas and reproduce selected aggregations with Hadoop Streaming. MongoDB will store the final aggregate documents, not the entire raw source by default.
