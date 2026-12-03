from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

MODEL_PATH = Path("models/churn_pipeline.joblib")


class Customer(BaseModel):
    gender: str
    SeniorCitizen: int = Field(ge=0, le=1)
    Partner: str
    Dependents: str
    tenure: float = Field(ge=0, le=72)
    PhoneService: str
    MultipleLines: str
    InternetService: str
    OnlineSecurity: str
    OnlineBackup: str
    DeviceProtection: str
    TechSupport: str
    StreamingTV: str
    StreamingMovies: str
    Contract: str
    PaperlessBilling: str
    PaymentMethod: str
    MonthlyCharges: float = Field(ge=18.25, le=118.75)
    TotalCharges: Optional[float] = Field(default=None, ge=18.8, le=8684.8)


class PredictionResponse(BaseModel):
    churn_probability: float
    prediction: int
    threshold: float


@asynccontextmanager
async def lifespan(application: FastAPI):
    if not MODEL_PATH.exists():
        application.state.artifact = None
    else:
        application.state.artifact = joblib.load(MODEL_PATH)
    yield
    application.state.artifact = None


app = FastAPI(
    title="Customer Churn Prediction API",
    description="Predicts whether a subscription customer is likely to churn.",
    version="1.0.0",
    lifespan=lifespan,
)


app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def web_app():
    return FileResponse("static/app.html")


@app.get("/health")
def health():
    artifact_loaded = getattr(app.state, "artifact", None) is not None
    return {"status": "ok" if artifact_loaded else "model_not_ready", "model_loaded": artifact_loaded}


@app.post("/predict", response_model=PredictionResponse)
def predict(customer: Customer):
    artifact = getattr(app.state, "artifact", None)
    if artifact is None:
        raise HTTPException(status_code=503, detail="Model is not trained or not loaded")

    row = customer.model_dump() if hasattr(customer, "model_dump") else customer.dict()
    frame = pd.DataFrame([row])
    probability = float(artifact["pipeline"].predict_proba(frame)[0, 1])
    threshold = float(artifact["threshold"])
    return PredictionResponse(
        churn_probability=probability,
        prediction=int(probability >= threshold),
        threshold=threshold,
    )
