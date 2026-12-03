# AI architecture

## Data flow

```text
processed_daily_data.csv
        |
        v
schema + value validation
        |
        +--> 2024 TimeSeriesSplit OOF residuals --> per-site calibration stats
        |
        +--> 2024 final per-site LinearRegression models
                                      |
                                      v
                               2025 predictions
                                      |
                                      v
                         residual + calibrated Z-score
                                      |
                                      v
              |z| >= 3 + CDD + 14-day residual/CDD slope
                                      |
                                      v
 normal / cooling_degradation / electrical_waste / critical_failure
                    |                              |
                    v                              v
           excess-kWh impact             backend SRS_v3 rows

2025 fuel telemetry --> unexplained fuel --> separate diesel candidates
```

## Module responsibilities

- `validation.py`: input schema, type, uniqueness, range, and year coverage.
- `preprocessing.py`: normalization for the already processed daily dataset. Raw aggregation is intentionally absent because it was not supplied.
- `features.py`: the exact nine precomputed features used by the final models.
- `calibration.py`: four-fold time-series out-of-fold residual statistics per site.
- `modeling.py`: final per-site linear models and 2025 prediction.
- `scoring.py`: residual verification, calibrated Z-score, direction, and threshold.
- `classification.py`: SRS v3 decision tree and residual-vs-CDD slope.
- `impact.py`: anomalous excess electricity and unexplained diesel detection.
- `evaluation.py`: ground-truth evaluation without changing model outputs.
- `backend_export.py`: strict adapter to the C# import contract.
- `pipeline.py`: deterministic orchestration and artifact writing.

The package has no dependency on the backend or frontend. Integration occurs through a versioned JSON file, preserving the existing application boundaries.

