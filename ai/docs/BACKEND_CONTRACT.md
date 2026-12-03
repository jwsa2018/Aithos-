# Backend AI import contract

The source of truth is `backend/Aithos.Infrastructure/Imports/AI/AiImportService.cs`. The endpoint is `POST /api/ai-import` with a JSON file containing a top-level array.

| JSON field | Python source | Backend behavior |
|---|---|---|
| `site_id` | `site_id` | Must match an imported tower. |
| `date` | observation date | Only the configured reporting year is retained. |
| `kwh_actual` | `grid_kwh` | Stored as actual consumption. |
| `kwh_expected` | model prediction | Stored as expected consumption. |
| `residual` | actual minus expected | Verified by Python tests. |
| `score_z` | OOF-calibrated residual Z-score | Used as supplied. |
| `classification` | SRS v3 tree | One of `normal`, `cooling_degradation`, `electrical_waste`, `critical_failure`. |
| `slope` | 14-day residual/CDD slope | `null` when fewer than five positive-CDD readings exist. |
| `reason` | deterministic class explanation | Required by the backend. |
| `wasted_kwh` | positive residual on anomalous rows | Zero for normal and negative-residual events. |
| `electricity_price_per_kwh` | approved CLI tariff | Required for truthful export. |
| `wasted_cost_jod` | wasted kWh × tariff | Calculated in Python. |
| `carbon_impact_kgco2e` | `null` | Ignored and recalculated by the backend. |
| `carbon_evaluated` | `false` | Replaced by backend configuration status. |
| `validation_status` | `validated` | Required literal. |
| `model_version` | `SRS_v3` | Required literal. |

The backend drops `diesel_theft` records and does not accept that value in its classification whitelist. Diesel candidates are therefore exported separately as analysis evidence, not inserted into the energy-anomaly table.

The supplied analysis JSON is not directly importable: it is a nested report, contains anomaly records only, does not include backend reason/validation/model fields, and leaves financial and carbon values null. The adapter resolves the structural mismatch without inventing the missing tariff.

