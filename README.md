# Customer Churn Prediction Pipeline

An end-to-end supervised learning project using the IBM Telco Customer Churn dataset. It cleans and validates data, engineers features, compares tuned classifiers, and serves the selected model through FastAPI.

## Features

- Median/mode imputation and one-hot encoding inside the deployable Scikit-learn pipeline
- Tenure groups, average monthly spend, and service count features
- Logistic regression, random forest, and histogram gradient boosting with cross-validation
- PR-AUC-based model comparison and business-cost-based threshold selection
- REST API with Swagger/ReDoc documentation
- Docker deployment support

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m src.download_data
python -m src.train
```

## API

```powershell
uvicorn src.api:app --host 127.0.0.1 --port 8000 --reload
```

- Health: `GET http://127.0.0.1:8000/health`
- Documentation: `http://127.0.0.1:8000/docs`
- Prediction: `POST http://127.0.0.1:8000/predict`

Example request:

```json
{
  "gender": "Female",
  "SeniorCitizen": 0,
  "Partner": "Yes",
  "Dependents": "No",
  "tenure": 12,
  "PhoneService": "Yes",
  "MultipleLines": "No",
  "InternetService": "Fiber optic",
  "OnlineSecurity": "No",
  "OnlineBackup": "Yes",
  "DeviceProtection": "No",
  "TechSupport": "No",
  "StreamingTV": "Yes",
  "StreamingMovies": "No",
  "Contract": "Month-to-month",
  "PaperlessBilling": "Yes",
  "PaymentMethod": "Electronic check",
  "MonthlyCharges": 85.0,
  "TotalCharges": 1020.0
}
```

## Docker

```powershell
docker build -t churn-api .
docker run --rm -p 8000:8000 churn-api
```

Train locally before building or mount `models/churn_pipeline.joblib` into the container.

## Tests

```powershell
pytest
```

## Business metric

The selected threshold is chosen using a default false-negative cost of 5 times a false-positive cost. This assumption can be changed in `src/evaluate.py` when retention costs are known.
