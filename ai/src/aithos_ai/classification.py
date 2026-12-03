import numpy as np
import pandas as pd

from .config import PipelineConfig


def classify_anomalies(
    scored: pd.DataFrame,
    oof_predictions: pd.DataFrame,
    processed_data: pd.DataFrame,
    config: PipelineConfig,
) -> pd.DataFrame:
    """Apply the final SRS v3 CDD/slope classification tree."""

    cdd_data = processed_data[["site_id", "date", "cdd"]].copy()
    history_2024 = oof_predictions.merge(
        cdd_data,
        on=["site_id", "date"],
        how="left",
        validate="one_to_one",
    )[["site_id", "date", "cdd", "residual"]]
    history_2025 = scored[["site_id", "date", "cdd", "residual"]].copy()
    history = (
        pd.concat([history_2024, history_2025], ignore_index=True)
        .drop_duplicates(["site_id", "date"], keep="last")
        .sort_values(["site_id", "date"])
        .reset_index(drop=True)
    )

    result = scored.copy()
    result["slope"] = np.nan
    for index, row in result[result["is_anomaly"]].iterrows():
        day = pd.Timestamp(row["date"])
        window = history[
            (history["site_id"] == row["site_id"])
            & (
                history["date"]
                >= day - pd.Timedelta(config.slope_window_days - 1, unit="D")
            )
            & (history["date"] <= day)
        ].dropna(subset=["cdd", "residual"])
        valid = window[window["cdd"] > 0]
        if len(valid) >= config.minimum_slope_samples and valid["cdd"].std() != 0:
            result.loc[index, "slope"] = np.polyfit(valid["cdd"], valid["residual"], 1)[0]

    result["classification"] = "normal"
    electrical = (
        (result["score_z"] > config.anomaly_threshold) & (result["cdd"] < 3)
    )
    critical = (
        (result["score_z"] < -config.anomaly_threshold) & (result["cdd"] > 5)
    )
    remaining = result["is_anomaly"] & ~electrical & ~critical

    result.loc[electrical, "classification"] = "electrical_waste"
    result.loc[critical, "classification"] = "critical_failure"
    result.loc[
        remaining & (result["slope"] > config.cooling_slope_threshold),
        "classification",
    ] = "cooling_degradation"
    result.loc[
        remaining
        & (
            (result["slope"] <= config.cooling_slope_threshold)
            | result["slope"].isna()
        ),
        "classification",
    ] = "electrical_waste"
    return result

