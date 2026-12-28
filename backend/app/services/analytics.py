import pandas as pd
import numpy as np


def calculate_summary(df):

    if df.empty:
        return {
            "total_records": 0,
            "message": "No agricultural data available"
        }

    numeric = df.select_dtypes(
        include=np.number
    )

    return {
        "total_records": int(len(df)),
        "total_columns": int(len(df.columns)),
        "missing_values": int(
            df.isnull().sum().sum()
        ),
        "statistics": numeric.describe().round(2).to_dict()
    }


def calculate_correlation(df):

    numeric = df.select_dtypes(
        include=np.number
    )

    if numeric.shape[1] < 2:
        return {}

    return numeric.corr().round(3).to_dict()


def crop_yield_analysis(df):

    if df.empty:
        return []

    required = {"crop", "yield"}

    if not required.issubset(df.columns):
        return []

    result = (
        df.groupby("crop")["yield"]
        .mean()
        .reset_index()
        .sort_values("yield", ascending=False)
    )

    return result.to_dict(orient="records")


def missing_value_report(df):

    if df.empty:
        return []

    result = pd.DataFrame({
        "column": df.columns,
        "missing_count": df.isnull().sum().values,
        "missing_percentage": (
            df.isnull().mean().values * 100
        ).round(2)
    })

    return result.to_dict(orient="records")