from typing import Any

import numpy as np
import pandas as pd

from .config import PipelineConfig
from .validation import DataValidationError


def score_anomalies(
    predictions: pd.DataFrame,
    calibration: dict[str, dict[str, Any]],
    config: PipelineConfig,
) -> pd.DataFrame:
    """Recalculate residual Z-scores and apply the supplied two-sided threshold."""

    scored = predictions.copy()
    scored["kwh_expected"] = scored["predicted_consumption"]
    calculated_residual = scored["grid_kwh"] - scored["kwh_expected"]
    if not np.allclose(calculated_residual, scored["residual"], rtol=1e-5, atol=1e-5):
        raise DataValidationError("Stored residuals do not match actual minus expected")

    def calculate_z(row: pd.Series) -> float:
        stats = calibration.get(str(row["site_id"]))
        if stats is None:
            raise DataValidationError(f"Missing calibration for {row['site_id']}")
        std = float(stats["residual_std"])
        if std <= 0:
            raise DataValidationError(f"Invalid residual standard deviation for {row['site_id']}")
        return (float(row["residual"]) - float(stats["residual_mean"])) / std

    scored["score_z"] = scored.apply(calculate_z, axis=1)
    scored["is_anomaly"] = scored["score_z"].abs() >= config.anomaly_threshold
    scored["anomaly_direction"] = np.select(
        [
            scored["score_z"] >= config.anomaly_threshold,
            scored["score_z"] <= -config.anomaly_threshold,
        ],
        ["high_consumption", "low_consumption"],
        default="normal",
    )
    scored["status"] = np.where(scored["is_anomaly"], "anomaly", "normal")
    return scored

