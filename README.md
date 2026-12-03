# Customer Churn Prediction Pipeline

**GitHub repository:** https://github.com/Krishna-7772/Customer-Churn-Prediction-Pipeline

An end-to-end supervised learning project using the IBM Telco Customer Churn dataset. It cleans and validates data, engineers features, compares tuned classifiers, and serves the selected model through FastAPI.

## Features

- Median/mode imputation and one-hot encoding inside the deployable Scikit-learn pipeline
- Tenure groups, average monthly spend, and service count features
- Logistic regression, random forest, and histogram gradient boosting with cross-validation
- PR-AUC-based model comparison and business-cost-based threshold selection
- REST API with Swagger/ReDoc documentation
- Docker deployment support
- Browser-based web interface—no JSON or PowerShell knowledge required

## Manual setup in PowerShell

Open PowerShell in the project folder, then run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m src.download_data
python -m src.train
python -m uvicorn src.api:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/ in a browser. Keep the PowerShell window open while using the web app.

## One-file web app launcher

To create the environment and open the web app without typing the setup commands manually:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\run_app.ps1
```

The script starts the API server and opens http://127.0.0.1:8000/ automatically.

## One-file complete test

To install dependencies, run unit tests, download the data, retrain the models, start the API, and test health and prediction endpoints:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\test_project.ps1
```

The script prints the health and prediction JSON responses and stops its temporary server when checks finish.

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

## Clone and run

```powershell
git clone https://github.com/Krishna-7772/Customer-Churn-Prediction-Pipeline.git
cd Customer-Churn-Prediction-Pipeline
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

The repository already contains the trained model. To retrain it:

```powershell
python -m src.download_data
python -m src.train
```

## Test the API

```powershell
uvicorn src.api:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/docs` and use `POST /predict`. You can also verify the service with this PowerShell command:

```powershell
python -c "import json,urllib.request; r=urllib.request.urlopen('http://127.0.0.1:8000/health'); print(r.read().decode())"
```

Run the automated tests:

```powershell
python -m pytest
```

## Browser web app

Start the application, then open http://127.0.0.1:8000/ in a browser:

```powershell
uvicorn src.api:app --host 127.0.0.1 --port 8000
```

Fill in the customer fields and select **Predict customer churn**. The page displays the churn probability and a Low Risk or High Risk result. API and browser validation limit monthly charges to $18.25–$118.75, total charges to $18.80–$8,684.80, and tenure to 0–72 months.

## Business metric

The selected threshold is chosen using a default false-negative cost of 5 times a false-positive cost. This assumption can be changed in `src/evaluate.py` when retention costs are known.

## Jupyter Notebook setup

After cloning the repository, open PowerShell in the project folder and run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\setup.ps1
```

This script:

- Creates or uses `.venv`
- Installs Jupyter, ipywidgets, Voilà, pandas, and visualization dependencies
- Registers a `Python (Churn Pipeline)` Jupyter kernel
- Recommends Python and Microsoft Jupyter VS Code extensions

Open `Customer_Churn_Pipeline.ipynb` in VS Code and select **Python (Churn Pipeline)** as the kernel.

Run Jupyter Notebook:

```powershell
.\.venv\Scripts\jupyter.exe notebook Customer_Churn_Pipeline.ipynb
```

Run the notebook as an interactive browser dashboard with Voilà:

```powershell
.\.venv\Scripts\voila.exe Customer_Churn_Pipeline.ipynb --port 8866
```

Open http://127.0.0.1:8866/

## VS Code extensions

The repository includes `.vscode/extensions.json`, `.vscode/settings.json`, and `.devcontainer/devcontainer.json`. VS Code will recommend:

- Microsoft Python
- Microsoft Jupyter
- Jupyter Keymap
- Jupyter Renderers
