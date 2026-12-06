# Module 6b — Project ticket

This ticket became our team's final project, **MachineX** ([team repository](https://github.com/Emannual20/Databases-Final-Project-Repository/tree/main)).

| | |
|---|---|
| **Person** | Tom Brown, maintenance technician at RICE & SHINE (agricultural machinery, five plants). Home plant Gütersloh, also covers Bielefeld. |
| **Problem** | Maintenance follows a fixed calendar, so Tom checks machines that run fine while machines that slowly drift from normal (rising vibration, new error messages) go unnoticed until they stop. Gütersloh supplies other plants, so one stop spreads. |
| **First query** | "Which machine needs a technician first?" For each machine, compare the last 24 hours with its own previous 7 days and rank machines by new errors and vibration above their normal level (`q1_morning_risk_list(as_of, plant)`). |
| **Data source** | The public Microsoft Azure Predictive Maintenance dataset (Kaggle): 100 machines, hourly telemetry for 2015 (voltage, rotation, pressure, vibration) plus errors, failures, maintenance and machine metadata (`PdM_*.csv`). |

**Where the data lives:** one SQLite file on the maintenance office PC (offline, one writer), with a monthly Parquet export read by DuckDB for the management report. This follows my Module 6b decision record: SQLite as the operational source, DuckDB over Parquet for large reports, no server.
