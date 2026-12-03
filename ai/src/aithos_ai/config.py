from dataclasses import dataclass


MODEL_FEATURES = (
    "cdd",
    "temp_avg",
    "cdd_lag1",
    "temp_avg_lag1",
    "traffic_avg_pct",
    "traffic_peak_pct",
    "outage_hours",
    "effective_outage_hours",
    "outage_hours_lag1",
)

REQUIRED_COLUMNS = (
    "site_id",
    "date",
    "grid_kwh",
    "genset_run_hours",
    "diesel_liters",
    "fuel_level_start",
    "fuel_level_end",
    "refill_flag",
    *MODEL_FEATURES,
)


@dataclass(frozen=True)
class PipelineConfig:
    """Configuration reproduced from the supplied final notebooks."""

    training_year: int = 2024
    prediction_year: int = 2025
    n_splits: int = 4
    test_size: int = 45
    anomaly_threshold: float = 3.0
    slope_window_days: int = 14
    minimum_slope_samples: int = 5
    cooling_slope_threshold: float = 0.5
    diesel_threshold_liters: float = 12.0
    floating_point_tolerance: float = 1e-8
    model_version: str = "SRS_v3"

