from pathlib import Path

import numpy as np
import pandas as pd

from .config import MODEL_FEATURES, REQUIRED_COLUMNS, PipelineConfig


class DataValidationError(ValueError):
    """Raised when an input cannot safely enter the model pipeline."""


def load_processed_data(path: str | Path) -> pd.DataFrame:
    data = pd.read_csv(path)
    return validate_processed_data(data)


def validate_processed_data(data: pd.DataFrame) -> pd.DataFrame:
    """Validate the processed daily-data contract used by the original models."""

    missing = sorted(set(REQUIRED_COLUMNS) - set(data.columns))
    if missing:
        raise DataValidationError(f"Missing required columns: {missing}")

    validated = data.copy()
    validated["site_id"] = validated["site_id"].astype("string").str.strip()
    validated["date"] = pd.to_datetime(validated["date"], errors="coerce")

    if validated["site_id"].isna().any() or validated["site_id"].eq("").any():
        raise DataValidationError("site_id contains missing or blank values")
    if validated["date"].isna().any():
        raise DataValidationError("date contains invalid values")
    if validated.duplicated(["site_id", "date"]).any():
        raise DataValidationError("Duplicate site_id/date records were found")

    numeric_columns = [
        column for column in REQUIRED_COLUMNS if column not in {"site_id", "date"}
    ]
    for column in numeric_columns:
        validated[column] = pd.to_numeric(validated[column], errors="coerce")

    if validated[numeric_columns].isna().any().any():
        bad = validated[numeric_columns].columns[
            validated[numeric_columns].isna().any()
        ].tolist()
        raise DataValidationError(f"Missing or non-numeric values in: {bad}")
    if not np.isfinite(validated[numeric_columns].to_numpy(dtype=float)).all():
        raise DataValidationError("Numeric input contains NaN or infinity")
    if (validated["grid_kwh"] < 0).any():
        raise DataValidationError("grid_kwh cannot be negative")
    if (validated["outage_hours"] < 0).any() or (validated["outage_hours"] > 24).any():
        raise DataValidationError("outage_hours must be between 0 and 24")
    if (validated["effective_outage_hours"] < 0).any():
        raise DataValidationError("effective_outage_hours cannot be negative")

    return validated.sort_values(["site_id", "date"]).reset_index(drop=True)


def validate_year_coverage(data: pd.DataFrame, config: PipelineConfig) -> None:
    years = set(data["date"].dt.year.unique())
    missing = {config.training_year, config.prediction_year} - years
    if missing:
        raise DataValidationError(f"Required years are missing: {sorted(missing)}")

    for site_id, site_data in data.groupby("site_id", sort=True):
        for year in (config.training_year, config.prediction_year):
            subset = site_data[site_data["date"].dt.year == year]
            if subset.empty:
                raise DataValidationError(f"{site_id} has no data for {year}")
            if subset[list(MODEL_FEATURES) + ["grid_kwh"]].isna().any().any():
                raise DataValidationError(f"{site_id} has incomplete model data for {year}")

