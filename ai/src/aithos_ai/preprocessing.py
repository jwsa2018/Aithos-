import pandas as pd

from .validation import validate_processed_data


def prepare_processed_daily_data(data: pd.DataFrame) -> pd.DataFrame:
    """Normalize types and ordering for an already processed daily dataset.

    The supplied archive did not contain the raw-to-daily aggregation or CDD
    derivation implementation. This function deliberately does not invent it.
    """

    return validate_processed_data(data)

