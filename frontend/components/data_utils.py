"""Dataset loading, time extraction, and filtering helpers."""

from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def get_data_dir() -> Path:
    """Resolve the active CSV data directory (backend/data or data)."""
    backend_data = PROJECT_ROOT / "backend" / "data"
    if backend_data.exists():
        return backend_data
    return PROJECT_ROOT / "data"


def load_dataset(filename: str) -> pd.DataFrame:
    """Load an uploaded override if present, otherwise read the CSV from disk."""
    uploaded_map = st.session_state.get("uploaded_datasets", {})
    if filename in uploaded_map and uploaded_map[filename] is not None:
        return uploaded_map[filename].copy()

    file_path = get_data_dir() / filename
    if not file_path.exists():
        return pd.DataFrame()

    try:
        return pd.read_csv(file_path)
    except (pd.errors.EmptyDataError, pd.errors.ParserError, OSError):
        return pd.DataFrame()


def save_uploaded_dataset(filename: str, df: pd.DataFrame) -> None:
    """Store an uploaded dataset in session state for immediate analytics use."""
    if "uploaded_datasets" not in st.session_state:
        st.session_state["uploaded_datasets"] = {}
    st.session_state["uploaded_datasets"][filename] = df.copy()


def reset_uploaded_dataset(filename: str) -> None:
    """Clear an uploaded dataset override to restore the default CSV."""
    uploaded_map = st.session_state.get("uploaded_datasets", {})
    uploaded_map.pop(filename, None)


def is_uploaded_dataset(filename: str) -> bool:
    """Return True if the dataset currently has an uploaded override in session."""
    return filename in st.session_state.get("uploaded_datasets", {})


def extract_year_quarter(df: pd.DataFrame) -> pd.DataFrame:
    """Derive standardized _year and _quarter columns from date, month, or quarter."""
    result = df.copy()
    month_col = next(
        (c for c in result.columns if c.lower() in ["month", "month_number"]),
        None,
    )
    quarter_col = next(
        (c for c in result.columns if c.lower() == "quarter"),
        None,
    )
    year_col = next(
        (c for c in result.columns if c.lower() == "year"),
        None,
    )
    date_col = next(
        (c for c in result.columns if c.lower() in ["date", "record_date"]),
        None,
    )

    if year_col:
        result["_year"] = pd.to_numeric(result[year_col], errors="coerce")
    elif date_col:
        dates = pd.to_datetime(result[date_col], errors="coerce")
        result["_year"] = dates.dt.year
    else:
        result["_year"] = pd.NA

    if quarter_col:
        result["_quarter"] = (
            result[quarter_col]
            .astype(str)
            .str.upper()
            .str.extract(r"(Q[1-4])", expand=False)
        )
    elif month_col:
        months = pd.to_numeric(result[month_col], errors="coerce")
        result["_quarter"] = (
            "Q" + (((months - 1) // 3 + 1).astype("Int64")).astype(str)
        )
    elif date_col:
        dates = pd.to_datetime(result[date_col], errors="coerce")
        result["_quarter"] = "Q" + dates.dt.quarter.astype("Int64").astype(str)
    else:
        result["_quarter"] = pd.NA

    return result


def apply_filters(
    df: pd.DataFrame,
    selected_state: str = "All States",
    selected_crop: str = "All Crops",
) -> pd.DataFrame:
    """Apply state and crop filters when matching columns exist."""
    if df is None or df.empty:
        return pd.DataFrame() if df is None else df.copy()

    result = df.copy()

    if selected_state != "All States":
        state_column = next(
            (col for col in result.columns if col.lower() == "state"),
            None,
        )
        if state_column:
            result = result[
                result[state_column].astype(str).str.strip().str.casefold()
                == selected_state.casefold()
            ]

    if selected_crop != "All Crops":
        crop_column = next(
            (
                col
                for col in result.columns
                if col.lower() in ["crop", "crop_type", "label"]
            ),
            None,
        )
        if crop_column:
            result = result[
                result[crop_column].astype(str).str.strip().str.casefold()
                == selected_crop.casefold()
            ]

    return result


def format_number(value) -> str:
    """Format numeric values for dashboard metrics."""
    try:
        return f"{float(value):,.2f}"
    except (TypeError, ValueError):
        return "N/A"
