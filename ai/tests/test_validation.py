import pandas as pd
import pytest

from aithos_ai.validation import DataValidationError, validate_processed_data


def test_rejects_duplicate_site_dates():
    row = {
        "site_id": "SITE-1",
        "date": "2025-01-01",
        "grid_kwh": 1,
        "genset_run_hours": 0,
        "diesel_liters": 0,
        "fuel_level_start": 1,
        "fuel_level_end": 1,
        "refill_flag": 0,
        "cdd": 0,
        "temp_avg": 10,
        "cdd_lag1": 0,
        "temp_avg_lag1": 9,
        "traffic_avg_pct": 10,
        "traffic_peak_pct": 20,
        "outage_hours": 0,
        "effective_outage_hours": 0,
        "outage_hours_lag1": 0,
    }
    with pytest.raises(DataValidationError, match="Duplicate"):
        validate_processed_data(pd.DataFrame([row, row]))

