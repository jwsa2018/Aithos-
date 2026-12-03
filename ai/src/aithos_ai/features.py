import pandas as pd

from .config import MODEL_FEATURES
from .validation import DataValidationError


def select_model_features(data: pd.DataFrame) -> pd.DataFrame:
    """Return the exact nine-feature matrix used by the supplied final models."""

    missing = sorted(set(MODEL_FEATURES) - set(data.columns))
    if missing:
        raise DataValidationError(
            "Required precomputed features are missing: " + ", ".join(missing)
        )
    return data.loc[:, list(MODEL_FEATURES)]

