from typing import Any

import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import TimeSeriesSplit

from .config import PipelineConfig
from .features import select_model_features
from .validation import DataValidationError


def calibrate_out_of_fold(
    data: pd.DataFrame, config: PipelineConfig
) -> tuple[pd.DataFrame, dict[str, dict[str, Any]]]:
    """Calculate per-site OOF residual statistics with time-ordered folds."""

    training = data[data["date"].dt.year == config.training_year]
    all_predictions: list[pd.DataFrame] = []
    statistics: dict[str, dict[str, Any]] = {}

    for site_id, tower in training.groupby("site_id", sort=True):
        tower = tower.sort_values("date").reset_index(drop=True)
        features = select_model_features(tower)
        target = tower["grid_kwh"]
        splitter = TimeSeriesSplit(
            n_splits=config.n_splits,
            test_size=config.test_size,
        )
        folds: list[pd.DataFrame] = []

        try:
            splits = list(splitter.split(features))
        except ValueError as exc:
            raise DataValidationError(
                f"Insufficient time-series samples for {site_id}: {exc}"
            ) from exc

        for fold, (train_index, test_index) in enumerate(splits, start=1):
            model = LinearRegression()
            model.fit(features.iloc[train_index], target.iloc[train_index])
            predicted = model.predict(features.iloc[test_index])
            fold_data = pd.DataFrame(
                {
                    "date": tower.iloc[test_index]["date"].to_numpy(),
                    "site_id": site_id,
                    "fold": fold,
                    "actual": target.iloc[test_index].to_numpy(),
                    "predicted_consumption": predicted,
                }
            )
            fold_data["residual"] = (
                fold_data["actual"] - fold_data["predicted_consumption"]
            )
            folds.append(fold_data)

        tower_oof = pd.concat(folds, ignore_index=True)
        residual_std = float(tower_oof["residual"].std())
        if residual_std <= 0:
            raise DataValidationError(f"OOF residual standard deviation is not positive for {site_id}")

        statistics[str(site_id)] = {
            "residual_mean": float(tower_oof["residual"].mean()),
            "residual_std": residual_std,
            "calibration_method": "TimeSeriesSplit",
            "n_splits": config.n_splits,
            "test_size": config.test_size,
            "oof_samples": int(len(tower_oof)),
        }
        all_predictions.append(tower_oof)

    if not all_predictions:
        raise DataValidationError("No OOF calibration predictions were generated")
    return pd.concat(all_predictions, ignore_index=True), statistics

