import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from aithos_ai.backend_export import BACKEND_FIELDS, BackendExportError, build_backend_rows
from aithos_ai.config import PipelineConfig
from aithos_ai.pipeline import run_pipeline


AI_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = AI_ROOT / "data" / "processed_daily_data.csv"
ORIGINAL_RESULTS = AI_ROOT / "artifacts" / "results"


@pytest.fixture(scope="session")
def completed_run(tmp_path_factory: pytest.TempPathFactory):
    output = tmp_path_factory.mktemp("pipeline-output")
    result = run_pipeline(DATA_PATH, output, electricity_price_per_kwh=0.10)
    scored = pd.read_csv(output / "anomaly_scored_2025.csv")
    backend = json.loads((output / "backend_ai_results_2025.json").read_text(encoding="utf-8"))
    return result, scored, backend, output


def test_pipeline_reproduces_supplied_final_counts(completed_run):
    result, scored, _, _ = completed_run
    assert result.prediction_rows == 2920
    assert result.anomaly_rows == 140
    assert result.diesel_candidates == 6
    assert scored["classification"].value_counts().to_dict() == {
        "normal": 2780,
        "cooling_degradation": 92,
        "electrical_waste": 36,
        "critical_failure": 12,
    }


def test_predictions_match_supplied_artifact(completed_run):
    _, _, _, output = completed_run
    generated = pd.read_csv(output / "batch_predictions_2025.csv").sort_values(
        ["site_id", "date"]
    )
    supplied = pd.read_csv(ORIGINAL_RESULTS / "batch_predictions_2025.csv").sort_values(
        ["site_id", "date"]
    )
    assert generated[["site_id", "date"]].reset_index(drop=True).equals(
        supplied[["site_id", "date"]].reset_index(drop=True)
    )
    for column in ["predicted_consumption", "expected", "residual", "z"]:
        assert np.allclose(generated[column], supplied[column], rtol=1e-10, atol=1e-10)


def test_backend_contract_is_exact_and_safe(completed_run):
    _, _, backend, _ = completed_run
    assert len(backend) == 2920
    assert set(backend[0]) == set(BACKEND_FIELDS)
    assert {row["model_version"] for row in backend} == {"SRS_v3"}
    assert {row["validation_status"] for row in backend} == {"validated"}
    assert {row["classification"] for row in backend} <= {
        "normal",
        "cooling_degradation",
        "electrical_waste",
        "critical_failure",
    }
    assert all(row["carbon_impact_kgco2e"] is None for row in backend)
    assert all(row["carbon_evaluated"] is False for row in backend)
    assert all(
        row["wasted_cost_jod"] == pytest.approx(row["wasted_kwh"] * 0.10)
        for row in backend
    )


def test_backend_export_fails_closed_without_tariff(completed_run):
    _, scored, _, _ = completed_run
    with pytest.raises(BackendExportError, match="approved electricity_price"):
        build_backend_rows(scored, None, PipelineConfig())

