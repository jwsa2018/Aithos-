import json
import math
from pathlib import Path

import pandas as pd

from .config import PipelineConfig


BACKEND_FIELDS = (
    "site_id",
    "date",
    "kwh_actual",
    "kwh_expected",
    "residual",
    "score_z",
    "classification",
    "slope",
    "reason",
    "wasted_kwh",
    "electricity_price_per_kwh",
    "wasted_cost_jod",
    "carbon_impact_kgco2e",
    "carbon_evaluated",
    "validation_status",
    "model_version",
)


class BackendExportError(ValueError):
    """Raised when a truthful backend-compatible export cannot be produced."""


def _reason(classification: str) -> str:
    return {
        "normal": "Consumption is within the calibrated expected range.",
        "cooling_degradation": (
            "Sustained positive residual-to-CDD slope suggests cooling degradation."
        ),
        "electrical_waste": (
            "Consumption exceeded the calibrated expectation without sufficient cooling-load evidence."
        ),
        "critical_failure": (
            "Consumption fell materially below the calibrated expectation during high cooling demand."
        ),
    }[classification]


def build_backend_rows(
    results: pd.DataFrame,
    electricity_price_per_kwh: float | None,
    config: PipelineConfig,
) -> list[dict[str, object]]:
    """Build the exact flat JSON contract consumed by AiImportService.cs.

    A tariff is mandatory because the backend uses non-null decimals for price
    and cost. The supplied archive explicitly contains no approved tariff.
    """

    if electricity_price_per_kwh is None:
        raise BackendExportError(
            "An approved electricity_price_per_kwh is required for backend export"
        )
    if not math.isfinite(electricity_price_per_kwh) or electricity_price_per_kwh < 0:
        raise BackendExportError("electricity_price_per_kwh must be a finite non-negative value")

    supported = {"normal", "cooling_degradation", "electrical_waste", "critical_failure"}
    unknown = sorted(set(results["classification"]) - supported)
    if unknown:
        raise BackendExportError(f"Unsupported backend classifications: {unknown}")

    rows: list[dict[str, object]] = []
    for row in results.sort_values(["site_id", "date"]).itertuples(index=False):
        slope = None if pd.isna(row.slope) else float(row.slope)
        wasted_kwh = float(row.wasted_kwh)
        record: dict[str, object] = {
            "site_id": str(row.site_id),
            "date": pd.Timestamp(row.date).strftime("%Y-%m-%d"),
            "kwh_actual": float(row.grid_kwh),
            "kwh_expected": float(row.kwh_expected),
            "residual": float(row.residual),
            "score_z": float(row.score_z),
            "classification": str(row.classification),
            "slope": slope,
            "reason": _reason(str(row.classification)),
            "wasted_kwh": wasted_kwh,
            "electricity_price_per_kwh": float(electricity_price_per_kwh),
            "wasted_cost_jod": wasted_kwh * float(electricity_price_per_kwh),
            # AiImportService intentionally recalculates carbon from deployment config.
            "carbon_impact_kgco2e": None,
            "carbon_evaluated": False,
            "validation_status": "validated",
            "model_version": config.model_version,
        }
        numeric = [
            "kwh_actual",
            "kwh_expected",
            "residual",
            "score_z",
            "wasted_kwh",
            "electricity_price_per_kwh",
            "wasted_cost_jod",
        ]
        if not all(math.isfinite(float(record[name])) for name in numeric):
            raise BackendExportError(f"Non-finite numeric value for {row.site_id} on {row.date}")
        rows.append(record)
    return rows


def write_backend_json(rows: list[dict[str, object]], path: str | Path) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(rows, indent=2, allow_nan=False), encoding="utf-8")

