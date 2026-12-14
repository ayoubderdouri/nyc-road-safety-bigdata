# Data dictionary

Dataset: [Motor Vehicle Collisions - Crashes](https://data.cityofnewyork.us/Public-Safety/Motor-Vehicle-Collisions-Crashes/h9gi-nx95/about_data)  
Dataset ID: `h9gi-nx95`  
Official field metadata: `https://data.cityofnewyork.us/api/views/h9gi-nx95/columns.json`

The collector requests only the fields listed below. Names are the API field names.

| Field | Meaning | Use |
|---|---|---|
| `collision_id` | Unique crash record identifier (text) | Primary key / pagination |
| `crash_date` | Date of collision | Year, month, weekday |
| `crash_time` | Time of collision | Hour analysis |
| `borough` | NYC borough | Geographic aggregation |
| `zip_code` | Incident ZIP code | Geographic detail |
| `latitude`, `longitude` | WGS84 coordinates | Heatmap |
| `on_street_name` | Street of collision | Street ranking |
| `off_street_name` | Nearest cross street | Context |
| `cross_street_name` | Street address, if known | Context |
| `number_of_persons_injured` | Persons injured | KPI |
| `number_of_persons_killed` | Persons killed | KPI |
| `number_of_pedestrians_injured` | Pedestrians injured | Vulnerable road users |
| `number_of_pedestrians_killed` | Pedestrians killed | Vulnerable road users |
| `number_of_cyclist_injured` | Cyclists injured | Vulnerable road users |
| `number_of_cyclist_killed` | Cyclists killed | Vulnerable road users |
| `number_of_motorist_injured` | Vehicle occupants injured | KPI |
| `number_of_motorist_killed` | Vehicle occupants killed | KPI |
| `contributing_factor_vehicle_1` | Reported factor for vehicle 1 | Factor analysis |
| `contributing_factor_vehicle_2` | Reported factor for vehicle 2 | Factor analysis |
| `vehicle_type_code1` | Vehicle 1 category/type | Vehicle analysis |
| `vehicle_type_code2` | Vehicle 2 category/type | Vehicle analysis |

## Important schema details

- `collision_id` is a **text** identifier, not an integer. The collector therefore uses quoted string keyset pagination (`collision_id > 'last_id'`).
- The API's `off_street_name` field is labelled “CROSS STREET NAME” in the portal; `cross_street_name` is labelled “OFF STREET NAME”. Keep the API field names unchanged in code.
- Some borough, ZIP, street and coordinate values are missing. Missing values are not fabricated.
- Latitude/longitude can contain invalid sentinel values (for example zero coordinates); the quality report flags coordinates outside the approximate NYC bounding box.
