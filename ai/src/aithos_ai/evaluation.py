import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix

from .config import PipelineConfig


def binary_metrics(matrix: np.ndarray) -> dict[str, float | int]:
    tn, fp, fn, tp = (int(value) for value in matrix.ravel())
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return {
        "true_positive": tp,
        "false_positive": fp,
        "false_negative": fn,
        "true_negative": tn,
        "accuracy": (tp + tn) / matrix.sum() if matrix.sum() else 0.0,
        "precision": precision,
        "recall": recall,
        "f1": 2 * precision * recall / (precision + recall) if precision + recall else 0.0,
    }


def evaluate_day_level(
    results: pd.DataFrame, ground_truth: pd.DataFrame, config: PipelineConfig
) -> dict[str, float | int]:
    """Reproduce the notebook's site-day binary evaluation, excluding diesel."""

    evaluated = results[["site_id", "date", "is_anomaly"]].copy()
    evaluated["true"] = 0
    truth = ground_truth.copy()
    truth["date_start"] = pd.to_datetime(truth["date_start"])
    truth["date_end"] = pd.to_datetime(truth["date_end"])
    for event in truth.itertuples(index=False):
        if int(event.expected_detection) != 1 or event.event_type == "diesel_theft":
            continue
        mask = (
            (evaluated["site_id"] == event.site_id)
            & evaluated["date"].between(event.date_start, event.date_end)
        )
        evaluated.loc[mask, "true"] = 1
    matrix = confusion_matrix(evaluated["true"], evaluated["is_anomaly"].astype(int), labels=[0, 1])
    return binary_metrics(matrix)

