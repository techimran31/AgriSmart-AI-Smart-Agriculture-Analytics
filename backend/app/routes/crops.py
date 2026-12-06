from fastapi import APIRouter, HTTPException

from app.services.data_service import (
    load_dataset,
    clean_dataset
)

from app.services.analytics import (
    calculate_summary,
    crop_yield_analysis,
    calculate_correlation
)

router = APIRouter(
    prefix="/crops",
    tags=["Crop Analytics"]
)


@router.get("/")
def get_crops():

    df = clean_dataset(
        load_dataset("crop_production.csv")
    )

    if df.empty:

        return {
            "message": "Crop production dataset not found",
            "records": []
        }

    return {
        "records": df.head(1000).to_dict(
            orient="records"
        ),
        "summary": calculate_summary(df),
        "yield_analysis": crop_yield_analysis(df),
        "correlation": calculate_correlation(df)
    }


@router.get("/yield")
def get_crop_yield():

    df = clean_dataset(
        load_dataset("crop_production.csv")
    )

    if df.empty:
        raise HTTPException(
            status_code=404,
            detail="Crop dataset unavailable"
        )

    return crop_yield_analysis(df)


@router.get("/summary")
def get_crop_summary():

    df = clean_dataset(
        load_dataset("crop_production.csv")
    )

    return calculate_summary(df)