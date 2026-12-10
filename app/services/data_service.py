from pathlib import Path

import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parents[3]

DATA_DIR = BASE_DIR / "data"


def load_dataset(filename):

    file_path = DATA_DIR / filename

    if not file_path.exists():

        return pd.DataFrame()

    return pd.read_csv(file_path)


def clean_dataset(df):

    df = df.copy()

    # Standardize column names
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    # Remove duplicate records
    df = df.drop_duplicates()

    # Convert numeric columns
    for col in df.columns:

        if df[col].dtype == "object":

            converted = pd.to_numeric(
                df[col],
                errors="coerce"
            )

            if converted.notna().sum() > 0:
                if converted.notna().sum() == df[col].notna().sum():
                    df[col] = converted

    # Fill missing numerical values
    numeric_columns = df.select_dtypes(
        include=np.number
    ).columns

    for col in numeric_columns:

        median_value = df[col].median()

        if pd.notna(median_value):
            df[col] = df[col].fillna(median_value)

    # Fill missing categorical values
    categorical_columns = df.select_dtypes(
        include="object"
    ).columns

    for col in categorical_columns:

        mode_value = df[col].mode()

        if not mode_value.empty:

            df[col] = df[col].fillna(
                mode_value.iloc[0]
            )

    return df


def dataset_information(df):

    return {
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "column_names": list(df.columns),
        "missing_values": int(
            df.isnull().sum().sum()
        ),
        "duplicate_rows": int(
            df.duplicated().sum()
        )
    }