from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db

from app.routes import (
    dashboard,
    crops,
    soil,
    weather,
    recommendation
)

app = FastAPI(

    title="AgriSmart AI",

    description=(
        "Smart Agriculture Analytics API "
        "for crop, soil, weather and recommendations."
    ),

    version="1.0.0"
)


app.add_middleware(

    CORSMiddleware,

    allow_origins=[
        "http://localhost:8501",
        "http://127.0.0.1:8501"
    ],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"]
)


@app.on_event("startup")
def startup():

    init_db()


app.include_router(
    dashboard.router,
    prefix="/api"
)

app.include_router(
    crops.router,
    prefix="/api"
)

app.include_router(
    soil.router,
    prefix="/api"
)

app.include_router(
    weather.router,
    prefix="/api"
)

app.include_router(
    recommendation.router,
    prefix="/api"
)


@app.get("/")
def home():

    return {

        "application": "AgriSmart AI",

        "message": "Agricultural Analytics API is running",

        "documentation": "/docs",

        "status": "online"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy"
    }