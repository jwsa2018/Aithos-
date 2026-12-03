# Recorded results and interpretation

These values come from outputs already stored in the supplied notebooks and result artifacts. They are preserved as historical evidence, not presented as independently collected production performance.

## Coverage and scoring

- Processed rows: 5,840 across eight generic sites.
- Model-training rows: 2,920 in 2024 (365 per site).
- Reporting rows: 2,920 in 2025 (365 per site).
- OOF calibration rows: 1,440 (180 per site).
- Final 2025 energy anomalies: 140 (4.79%).
- Final classifications: 92 cooling degradation, 36 electrical waste, 12 critical failure, and 2,780 normal.
- Final unexplained-diesel candidates: 6 at a 12-litre threshold with `1e-8` tolerance.

## Recorded model error by site

| Site | MAE (kWh) | RMSE (kWh) | Bias (kWh) |
|---|---:|---:|---:|
| COLD-01 | 3.546 | 4.590 | 0.221 |
| COLD-02 | 3.616 | 4.860 | -0.240 |
| HOT-01 | 9.109 | 15.126 | 3.990 |
| HOT-02 | 6.346 | 10.948 | 0.363 |
| REMOTE-01 | 6.777 | 11.021 | 3.220 |
| REMOTE-02 | 6.365 | 10.943 | 1.954 |
| TRAFFIC-01 | 8.267 | 14.112 | 3.796 |
| TRAFFIC-02 | 6.096 | 7.394 | 1.185 |

## Recorded ground-truth evaluation

- Site-day binary evaluation: accuracy 0.9496, precision 0.8929, recall 0.4864, F1 0.6297 (TP 125, FP 15, FN 132, TN 2,642).
- Event-level evaluation across 22 labeled events: 16/16 expected events detected and 6/6 expected non-events not detected in the supplied evaluation, yielding recorded accuracy/precision/recall/F1 of 1.0.
- Diesel subset: 6 true positives, 0 false positives, 0 false negatives in the supplied ground truth.

The perfect event-level and diesel values are evaluation-set results on a small supplied ground truth and should not be generalized to unseen real networks. The lower site-day recall is important context and should be reported alongside event-level metrics.

## Known limitations

- The evaluation and threshold selection use the supplied synthetic/processed dataset; external validation is absent.
- Twenty-three anomalous rows lack a slope because fewer than five positive-CDD readings exist in their 14-day windows; the final notebook falls back to electrical waste.
- Financial cost and carbon estimates are null in the original report because approved factors were not provided.
- The pipeline is linear and per-site. No XGBoost comparison is available in the supplied work.

