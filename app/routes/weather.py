
from fastapi import APIRouter, HTTPException
from app.services.weather_service import get_weather

router = APIRouter(
    prefix="/weather",
    tags=["Weather"]
)


@router.get("/")
def weather_dashboard(latitude: float = 17.3850, longitude: float = 78.4867):
    """
    Get current weather and forecast.
    Default location: Hyderabad, Telangana.
    """

    try:
        return get_weather(latitude, longitude)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Weather service error: {str(e)}"
        )
