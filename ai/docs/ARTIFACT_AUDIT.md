# Original artifact audit

## Final implementations retained

- `train_tower_models.ipynb`: final per-site linear regression, four-fold `TimeSeriesSplit` OOF calibration, final 2024 fit, and 2025 prediction.
- `anomaly_scoring_srs_v3_final.ipynb`: final residual verification, `|z| >= 3` scoring, 14-day residual/CDD slope, SRS v3 classification, diesel reconciliation, and report export.
- `confusion_matrix_analysis.ipynb`: final day-level, event-level, and type-level evaluation against the supplied ground truth.
- Eight `model_<SITE>_v1.joblib` files: serialized `LinearRegression` objects created with scikit-learn 1.6.1.
- The supplied processed data, ground truth, predictions, calibration artifacts, and final nested report.

## Duplicate or superseded notebook work

- The first anomaly classification cell is superseded by the later SRS v3 slope-aware classification cell.
- Several cells repeat residual, Z-score, coverage, missing-value, slope, and file audits. They are useful evidence but are not separate pipeline stages.
- A diesel threshold of 15 litres is exploratory. The recorded final rule is 12 litres with `1e-8` floating-point tolerance.
- Early model-file checks expect eight models plus eight per-site stats files under different names. The supplied archive contains eight consolidated joblib models and a consolidated calibration JSON instead.
- Colab file discovery/upload/download cells and absolute `/content/...` paths are environment-specific and are replaced by CLI paths.
- The training notebook places the OOF-generation cell after a cell that consumes its output. The package makes the true dependency order explicit.

## Missing or unverified material

- No XGBoost source, serialized booster, feature importance, or hyperparameters were supplied.
- No raw-to-daily data validation/aggregation implementation or CDD derivation was supplied; only the processed daily table exists.
- No standalone `calibration_stats.json` file was supplied, although its values are embedded in the final report and discussed in notebook output.
- No approved electricity tariff was supplied. The original final report records financial values as null.
- No approved source-side emissions factor was supplied. The original final report records carbon values as null; the backend owns this calculation.
- No dataset-generation script, data dictionary, license, or independent evidence of synthetic-data provenance was supplied.
- No CI configuration for Python existed in the original repository.

## Dependency identification

Imports across the notebooks require pandas, NumPy, joblib, scikit-learn, and matplotlib. `google.colab` was used only for notebook file transfer and is not a production dependency. Scikit-learn is fixed to 1.6.1 because that version is embedded in all eight serialized models.

