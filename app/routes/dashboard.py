from fastapi import APIRouter

from app.services.data_service import (
    load_dataset,
    clean_dataset
)

from app.services.analytics import (
    calculate_summary,
    crop_yield_analysis
)

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)


@router.get("/")
def get_dashboard():

    crops = clean_dataset(
        load_dataset("crop_production.csv")
    )

    soil = clean_dataset(
        load_dataset("soil_data.csv")
    )

    return {

        "project": "AgriSmart AI",

        "crop_records": len(crops),

        "soil_records": len(soil),

        "crop_summary": calculate_summary(crops),

        "soil_summary": calculate_summary(soil),

        "top_yield_crops": crop_yield_analysis(crops),

        "status": "success"
    }