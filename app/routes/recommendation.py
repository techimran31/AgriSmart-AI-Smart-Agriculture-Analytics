from pathlib import Path

import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parents[3]

DATA_FILE = BASE_DIR / "data" / "crop_recommendation.csv"

FEATURES = [
    "N",
    "P",
    "K",
    "temperature",
    "humidity",
    "ph",
    "rainfall"
]


class CropRecommendationService:

    def __init__(self):

        self.model = None
        self.accuracy = None
        self.crop_classes = []

        self.train_model()

    def train_model(self):

        if not DATA_FILE.exists():
            return False

        df = pd.read_csv(DATA_FILE)

        required = FEATURES + ["label"]

        if not set(required).issubset(df.columns):
            return False

        df = df[required].dropna()

        if len(df) < 20:
            return False

        if df["label"].nunique() < 2:
            return False

        X = df[FEATURES]
        y = df["label"]

        if y.value_counts().min() < 2:
            return False

        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=0.2,
            random_state=42,
            stratify=y
        )

        self.model = RandomForestClassifier(
            n_estimators=200,
            max_depth=15,
            random_state=42,
            class_weight="balanced"
        )

        self.model.fit(X_train, y_train)

        predictions = self.model.predict(X_test)

        self.accuracy = round(
            accuracy_score(y_test, predictions) * 100,
            2
        )

        self.crop_classes = list(
            self.model.classes_
        )

        return True

    def predict(self, values):

        if self.model is None:

            raise ValueError(
                "A valid labelled crop recommendation dataset "
                "is required before making ML predictions."
            )

        input_df = pd.DataFrame(
            [values],
            columns=FEATURES
        )

        probabilities = self.model.predict_proba(
            input_df
        )[0]

        results = sorted(
            zip(self.model.classes_, probabilities),
            key=lambda item: item[1],
            reverse=True
        )

        return [
            {
                "crop": str(crop),
                "probability": round(float(score) * 100, 2)
            }
            for crop, score in results[:5]
        ]


recommendation_service = CropRecommendationService()


from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(
    prefix="/recommendation",
    tags=["Crop Recommendation"]
)


class CropFeatures(BaseModel):
    N: float = Field(..., ge=0)
    P: float = Field(..., ge=0)
    K: float = Field(..., ge=0)
    temperature: float
    humidity: float = Field(..., ge=0, le=100)
    ph: float = Field(..., gt=0, le=14)
    rainfall: float = Field(..., ge=0)


@router.get("/status")
def recommendation_status():
    return {
        "model_loaded": recommendation_service.model is not None,
        "accuracy": recommendation_service.accuracy,
        "available_crops": recommendation_service.crop_classes
    }


@router.post("/")
def recommend_crop(data: CropFeatures):
    try:
        values = [
            data.N,
            data.P,
            data.K,
            data.temperature,
            data.humidity,
            data.ph,
            data.rainfall
        ]

        predictions = recommendation_service.predict(values)

        return {
            "success": True,
            "recommendations": predictions,
            "model_accuracy": recommendation_service.accuracy
        }

    except ValueError as e:
        raise HTTPException(
            status_code=503,
            detail=str(e)
        )
