from fastapi import APIRouter

from app.services.data_service import (
    load_dataset,
    clean_dataset
)

from app.services.analytics import (
    calculate_summary,
    calculate_correlation,
    missing_value_report
)

router = APIRouter(
    prefix="/soil",
    tags=["Soil Analytics"]
)


@router.get("/")
def get_soil():

    df = clean_dataset(
        load_dataset("soil_data.csv")
    )

    if df.empty:

        return {
            "message": "Soil dataset not available",
            "records": []
        }

    return {

        "records": df.head(1000).to_dict(
            orient="records"
        ),

        "summary": calculate_summary(df),

        "correlation": calculate_correlation(df),

        "missing_report": missing_value_report(df)
    }


@router.get("/summary")
def get_soil_summary():

    df = clean_dataset(
        load_dataset("soil_data.csv")
    )

    return calculate_summary(df)