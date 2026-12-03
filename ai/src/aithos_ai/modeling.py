from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.linear_model import LinearRegression

from .config import PipelineConfig
from .features import select_model_features
from .validation import DataValidationError


def train_and_predict(
    data: pd.DataFrame,
    calibration: dict[str, dict[str, Any]],
    model_directory: str | Path,
    config: PipelineConfig,
) -> pd.DataFrame:
    """Train one final linear model per site and predict the reporting year."""

    model_path = Path(model_directory)
    model_path.mkdir(parents=True, exist_ok=True)
    predictions: list[pd.DataFrame] = []

    for site_id, tower in data.groupby("site_id", sort=True):
        site_key = str(site_id)
        train = tower[tower["date"].dt.year == config.training_year].copy()
        predict = tower[tower["date"].dt.year == config.prediction_year].copy()
        if train.empty or predict.empty:
            raise DataValidationError(f"Missing training or prediction data for {site_key}")
        if site_key not in calibration:
            raise DataValidationError(f"Missing OOF calibration for {site_key}")

        model = LinearRegression()
        model.fit(select_model_features(train), train["grid_kwh"])
        joblib.dump(model, model_path / f"model_{site_key}_v1.joblib")

        expected = model.predict(select_model_features(predict))
        predict["predicted_consumption"] = expected
        predict["expected"] = expected
        predict["residual"] = predict["grid_kwh"].to_numpy() - expected
        stats = calibration[site_key]
        predict["z"] = (
            predict["residual"] - float(stats["residual_mean"])
        ) / float(stats["residual_std"])
        predictions.append(predict)

    return pd.concat(predictions, ignore_index=True)

