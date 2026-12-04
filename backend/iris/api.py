from functools import lru_cache
from typing import Annotated

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .schema import FEATURES, MODEL_PATH

app = FastAPI(title="Iris SVM API")
Measurement = Annotated[float, Field(gt=0, allow_inf_nan=False, strict=True)]


class Flower(BaseModel):
    sepal_length: Measurement
    sepal_width: Measurement
    petal_length: Measurement
    petal_width: Measurement


@lru_cache(maxsize=1)
def model_bundle():
    try:
        import joblib
        return joblib.load(MODEL_PATH)
    except (OSError, ImportError, ValueError, EOFError) as exc:
        raise HTTPException(503, "Mô hình Iris chưa sẵn sàng.") from exc


@app.get("/health")
def health():
    return {"status": "ready", "model_version": model_bundle()["version"]}


@app.post("/v1/predict")
def predict(flower: Flower):
    bundle = model_bundle()
    values = [getattr(flower, feature) for feature in FEATURES]
    species = bundle["model"].predict([values])[0]
    return {"species": str(species), "model_version": bundle["version"]}
