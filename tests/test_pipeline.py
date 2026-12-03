import pytest
import pandas as pd

from src.data import load_data
from src.features import FeatureEngineer


def test_feature_engineering_adds_required_features():
    frame = pd.DataFrame([{
        "tenure": 24,
        "TotalCharges": 2400,
        "PhoneService": "Yes",
        "MultipleLines": "No",
        "InternetService": "Fiber optic",
        "OnlineSecurity": "Yes",
        "OnlineBackup": "No",
        "DeviceProtection": "Yes",
        "TechSupport": "No",
        "StreamingTV": "Yes",
        "StreamingMovies": "No",
    }])
    transformed = FeatureEngineer().fit_transform(frame)
    assert {"tenure_group", "average_monthly_spend", "service_count"}.issubset(transformed.columns)
    assert transformed.loc[0, "tenure_group"] == "Growing"


def test_api_payload_validation_rejects_negative_tenure():
    from src.api import Customer
    import pytest
    from pydantic import ValidationError

    payload = {
        "gender": "Male", "SeniorCitizen": 0, "Partner": "No", "Dependents": "No",
        "tenure": -1, "PhoneService": "Yes", "MultipleLines": "No",
        "InternetService": "DSL", "OnlineSecurity": "No", "OnlineBackup": "No",
        "DeviceProtection": "No", "TechSupport": "No", "StreamingTV": "No",
        "StreamingMovies": "No", "Contract": "Month-to-month",
        "PaperlessBilling": "Yes", "PaymentMethod": "Electronic check",
        "MonthlyCharges": 50.0, "TotalCharges": 100.0,
    }
    with pytest.raises(ValidationError):
        Customer(**payload)


def test_api_rejects_extreme_monthly_charge():
    from src.api import Customer
    from pydantic import ValidationError

    payload = {
        "gender": "Female", "SeniorCitizen": 0, "Partner": "Yes", "Dependents": "No",
        "tenure": 12, "PhoneService": "Yes", "MultipleLines": "No",
        "InternetService": "Fiber optic", "OnlineSecurity": "No", "OnlineBackup": "Yes",
        "DeviceProtection": "No", "TechSupport": "No", "StreamingTV": "Yes",
        "StreamingMovies": "No", "Contract": "Month-to-month",
        "PaperlessBilling": "Yes", "PaymentMethod": "Electronic check",
        "MonthlyCharges": 800000000000.0, "TotalCharges": 1020.0,
    }
    try:
        Customer(**payload)
        assert False, "Extreme monthly charge should be rejected"
    except ValidationError:
        pass


def test_api_health_and_prediction_with_trained_artifact():
    pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient
    from src.api import app

    payload = {
        "gender": "Female", "SeniorCitizen": 0, "Partner": "Yes", "Dependents": "No",
        "tenure": 12, "PhoneService": "Yes", "MultipleLines": "No",
        "InternetService": "Fiber optic", "OnlineSecurity": "No", "OnlineBackup": "Yes",
        "DeviceProtection": "No", "TechSupport": "No", "StreamingTV": "Yes",
        "StreamingMovies": "No", "Contract": "Month-to-month",
        "PaperlessBilling": "Yes", "PaymentMethod": "Electronic check",
        "MonthlyCharges": 85.0, "TotalCharges": 1020.0,
    }

    with TestClient(app) as client:
        health = client.get("/health")
        assert health.status_code == 200
        assert health.json()["model_loaded"] is True

        response = client.post("/predict", json=payload)
        assert response.status_code == 200
        result = response.json()
        assert 0.0 <= result["churn_probability"] <= 1.0
        assert result["prediction"] in {0, 1}


def test_web_app_route():
    from fastapi.testclient import TestClient
    from src.api import app

    with TestClient(app) as client:
        response = client.get("/")
        assert response.status_code == 200
        assert "Customer Churn Predictor" in response.text
