## Aithos — My AI Contributions

Aithos is a team-developed intelligent telecommunications energy monitoring platform built during the Orange Summer Challenge.

As a member of the AI team, my primary contributions included:

- Synthetic data validation and quality assurance.
- Anomaly scoring and threshold calibration.
- Analysis of expected versus actual energy consumption.
- Financial leakage estimation.
- Excess electricity and unexplained diesel consumption analysis.
- Carbon impact estimation.
- AI pipeline evaluation and result validation.
- Translating AI outputs into actionable business insights.

This repository represents a collaborative project. My individual contributions focused on artificial intelligence, data science, energy analytics, and business impact assessment.

## Reproducible AI pipeline

The original Python work is integrated under [`ai/`](ai/README.md). That directory contains:

- a reproducible per-tower linear-regression and out-of-fold calibration pipeline;
- the final SRS v3 anomaly scoring and classification logic;
- diesel-loss, financial-leakage, carbon handoff, and evaluation code;
- the exact backend JSON adapter used by `AiImportService.cs`;
- byte-preserved source notebooks, models, datasets, and result artifacts; and
- tests, provenance, security notes, and an audit of superseded experiments.

The supplied artifacts do not contain an XGBoost implementation. The integration therefore identifies XGBoost as missing rather than presenting the provided linear models as XGBoost.
