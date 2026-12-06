
from pathlib import Path

import pandas as pd

# Project root: AgriSmart-AI/
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"


def load_dataset(filename):
    """Load a CSV file from the project's data folder."""
    file_path = DATA_DIR / filename

    if not file_path.exists():
        return pd.DataFrame()

    try:
        return pd.read_csv(file_path)
    except (pd.errors.EmptyDataError, pd.errors.ParserError, OSError):
        return pd.DataFrame()


def apply_filters(df, selected_state="All States",
                  selected_crop="All Crops"):
    """Apply state and crop filters when matching columns exist."""

    if df is None or df.empty:
        return pd.DataFrame() if df is None else df.copy()

    result = df.copy()

    if selected_state != "All States":
        state_column = next(
            (col for col in result.columns if col.lower() == "state"),
            None
        )

        if state_column:
            result = result[
                result[state_column].astype(str).str.strip().str.casefold()
                == selected_state.casefold()
            ]

    if selected_crop != "All Crops":
        crop_column = next(
            (
                col for col in result.columns
                if col.lower() in ["crop", "crop_type"]
            ),
            None
        )

        if crop_column:
            result = result[
                result[crop_column].astype(str).str.strip().str.casefold()
                == selected_crop.casefold()
            ]

    return result


def format_number(value):
    """Format numeric values for dashboard metrics."""
    try:
        return f"{float(value):,.2f}"
    except (TypeError, ValueError):
        return "N/A"
