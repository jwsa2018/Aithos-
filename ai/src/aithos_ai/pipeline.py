from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

import pandas as pd

from .backend_export import BackendExportError, build_backend_rows, write_backend_json
from .calibration import calibrate_out_of_fold
from .classification import classify_anomalies
from .config import PipelineConfig
from .impact import calculate_energy_impact, detect_diesel_loss
from .modeling import train_and_predict
from .scoring import score_anomalies
from .validation import load_processed_data, validate_year_coverage


@dataclass(frozen=True)
class PipelineResult:
    output_directory: Path
    prediction_rows: int
    anomaly_rows: int
    diesel_candidates: int
    backend_json: Path | None


def _write_json(data: Any, path: Path) -> None:
    path.write_text(json.dumps(data, indent=2, allow_nan=False), encoding="utf-8")


def run_pipeline(
    data_path: str | Path,
    output_directory: str | Path,
    electricity_price_per_kwh: float | None = None,
    config: PipelineConfig | None = None,
) -> PipelineResult:
    """Run calibration, training, scoring, classification, impact, and export."""

    resolved_config = config or PipelineConfig()
    output = Path(output_directory)
    output.mkdir(parents=True, exist_ok=True)
    models = output / "models"

    data = load_processed_data(data_path)
    validate_year_coverage(data, resolved_config)
    oof, calibration = calibrate_out_of_fold(data, resolved_config)
    predictions = train_and_predict(data, calibration, models, resolved_config)
    scored = score_anomalies(predictions, calibration, resolved_config)
    classified = classify_anomalies(scored, oof, data, resolved_config)
    results = calculate_energy_impact(classified)
    diesel = detect_diesel_loss(predictions, resolved_config)

    oof.to_csv(output / "calibration_oof_predictions_2024.csv", index=False)
    _write_json(calibration, output / "calibration_stats_oof_2024.json")
    predictions.to_csv(output / "batch_predictions_2025.csv", index=False)
    results.to_csv(output / "anomaly_scored_2025.csv", index=False)
    diesel.to_csv(output / "diesel_candidates_2025.csv", index=False)

    backend_path: Path | None = None
    export_status: dict[str, object]
    try:
        rows = build_backend_rows(results, electricity_price_per_kwh, resolved_config)
        backend_path = output / "backend_ai_results_2025.json"
        write_backend_json(rows, backend_path)
        export_status = {"created": True, "records": len(rows)}
    except BackendExportError as exc:
        export_status = {"created": False, "reason": str(exc)}

    classification_counts = {
        str(key): int(value)
        for key, value in results["classification"].value_counts().items()
    }
    metadata = {
        "model_family": "per-site linear regression",
        "model_version": resolved_config.model_version,
        "training_year": resolved_config.training_year,
        "prediction_year": resolved_config.prediction_year,
        "prediction_rows": int(len(results)),
        "anomaly_rows": int(results["is_anomaly"].sum()),
        "classification_distribution": classification_counts,
        "diesel_candidates": int(len(diesel)),
        "backend_export": export_status,
    }
    _write_json(metadata, output / "run_metadata.json")

    return PipelineResult(
        output_directory=output,
        prediction_rows=int(len(results)),
        anomaly_rows=int(results["is_anomaly"].sum()),
        diesel_candidates=int(len(diesel)),
        backend_json=backend_path,
    )

