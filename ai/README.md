# Aithos AI

This directory turns the original Google Colab work into a reproducible Python package without changing the existing C# backend or TypeScript frontend. Byte-identical copies of all supplied artifacts are retained under organized names and covered by SHA-256 provenance records.

## What is implemented

The supplied final implementation is a deterministic, per-site `sklearn.linear_model.LinearRegression` pipeline—not XGBoost. It:

1. validates the processed daily telemetry contract;
2. uses 2024 data for four-fold time-series out-of-fold calibration;
3. trains one final model per tower and predicts 2025 consumption;
4. calculates `residual = actual - expected` and a per-tower calibrated Z-score;
5. flags two-sided anomalies at `|z| >= 3`;
6. applies the SRS v3 CDD and 14-day residual-slope classification tree;
7. calculates anomalous excess electricity and unexplained diesel loss;
8. optionally evaluates predictions against the supplied ground truth; and
9. exports the flat `SRS_v3` JSON contract expected by the C# backend.

No XGBoost code, model, or hyperparameters were present in the source archive. Raw-data aggregation, CDD derivation, an approved electricity tariff, and an approved source-side carbon factor were also not supplied. Those gaps are documented rather than reconstructed from assumptions.

## Directory layout

```text
ai/
├── artifacts/
│   ├── models/            # byte-preserved supplied sklearn 1.6.1 models
│   └── results/           # byte-preserved supplied predictions and reports
├── data/                  # supplied processed telemetry and ground truth
├── docs/                  # contracts, audit, provenance, security, results
├── notebooks/original/    # byte-preserved original exploratory notebooks
├── src/aithos_ai/         # maintainable production pipeline
├── tests/                 # contract and end-to-end regression tests
├── pyproject.toml
└── requirements.txt
```

## Reproduce the pipeline

Python 3.10–3.13 is supported. From `ai/`:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest
python -m aithos_ai \
  --data data/processed_daily_data.csv \
  --output-dir outputs/reproduction
```

The last command reproduces model, calibration, scoring, classification, and diesel artifacts. It intentionally does not create backend JSON without an approved tariff.

To create backend-importable JSON, provide the approved JOD/kWh value:

```bash
python -m aithos_ai \
  --data data/processed_daily_data.csv \
  --output-dir outputs/backend \
  --electricity-price <approved-jod-per-kwh>
```

Do not substitute a portfolio/demo value for the approved tariff. The backend recalculates carbon impact from `Carbon:EmissionFactorKgCo2ePerKwh`; the Python exporter sends carbon as unevaluated so deployment configuration remains authoritative.

## Backend compatibility

`backend_export.py` produces one flat row per site-day with the exact property names read by `backend/Aithos.Infrastructure/Imports/AI/AiImportService.cs`. It enforces:

- `model_version == "SRS_v3"`;
- `validation_status == "validated"`;
- only backend-supported classifications;
- finite numeric values and ISO dates;
- a required approved electricity tariff; and
- no `diesel_theft` rows, because the backend explicitly excludes that class.

See [`docs/BACKEND_CONTRACT.md`](docs/BACKEND_CONTRACT.md) for the complete mapping.

## Evidence and limitations

The original recorded results are preserved, not reworded as new experiments. See [`docs/RESULTS.md`](docs/RESULTS.md) for metrics and caveats, [`docs/ARTIFACT_AUDIT.md`](docs/ARTIFACT_AUDIT.md) for final vs. superseded code, and [`docs/CONTRIBUTIONS.md`](docs/CONTRIBUTIONS.md) for attribution boundaries.

Serialized `.joblib` files can execute code when loaded. Only load the preserved models if their provenance is trusted. The reproducible path trains fresh models from the CSV instead.

