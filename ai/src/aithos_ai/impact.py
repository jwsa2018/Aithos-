import numpy as np
import pandas as pd

from .config import PipelineConfig


def calculate_energy_impact(classified: pd.DataFrame) -> pd.DataFrame:
    """Calculate anomalous excess electricity; negative anomalies are not waste."""

    impact = classified.copy()
    impact["wasted_kwh"] = np.where(
        impact["is_anomaly"], impact["residual"].clip(lower=0), 0.0
    )
    return impact


def detect_diesel_loss(
    predictions: pd.DataFrame, config: PipelineConfig
) -> pd.DataFrame:
    """Reproduce the final unexplained-fuel threshold with float tolerance."""

    fuel = predictions.copy()
    fuel["fuel_drop"] = fuel["fuel_level_start"] - fuel["fuel_level_end"]
    fuel["unexplained_fuel"] = fuel["fuel_drop"] - fuel["diesel_liters"]
    threshold = config.diesel_threshold_liters - config.floating_point_tolerance
    return fuel[fuel["unexplained_fuel"] >= threshold].copy()

