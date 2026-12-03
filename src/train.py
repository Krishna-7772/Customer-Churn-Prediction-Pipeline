from pathlib import Path
import argparse
import joblib
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.data import make_split
from src.evaluate import choose_threshold, evaluate, write_report
from src.features import FeatureEngineer


def build_pipeline(model):
    numeric_features = [
        "tenure", "MonthlyCharges", "TotalCharges", "average_monthly_spend", "service_count"
    ]
    categorical_features = [
        "gender", "SeniorCitizen", "Partner", "Dependents", "PhoneService",
        "MultipleLines", "InternetService", "OnlineSecurity", "OnlineBackup",
        "DeviceProtection", "TechSupport", "StreamingTV", "StreamingMovies",
        "Contract", "PaperlessBilling", "PaymentMethod", "tenure_group",
    ]

    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])
    preprocessing = ColumnTransformer([
        ("numeric", numeric_pipeline, numeric_features),
        ("categorical", categorical_pipeline, categorical_features),
    ])

    return Pipeline([
        ("features", FeatureEngineer()),
        ("preprocessing", preprocessing),
        ("classifier", model),
    ])


def train(data_path: str, model_path: str, report_path: str):
    X_train, X_test, y_train, y_test = make_split(data_path)

    candidates = {
        "logistic_regression": (
            build_pipeline(LogisticRegression(max_iter=2000, random_state=42, class_weight="balanced")),
            {"classifier__C": [0.1, 1.0, 10.0]},
        ),
        "random_forest": (
            build_pipeline(RandomForestClassifier(random_state=42, class_weight="balanced", n_jobs=-1)),
            {"classifier__n_estimators": [100, 200], "classifier__max_depth": [8, None]},
        ),
        "gradient_boosting": (
            build_pipeline(HistGradientBoostingClassifier(random_state=42)),
            {"classifier__learning_rate": [0.05, 0.1], "classifier__max_iter": [100, 200]},
        ),
    }

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    trained = {}
    cv_results = {}

    for name, (pipeline, parameter_grid) in candidates.items():
        search = GridSearchCV(
            pipeline, parameter_grid, scoring="average_precision", cv=cv,
            n_jobs=-1, refit=True,
        )
        search.fit(X_train, y_train)
        trained[name] = search.best_estimator_
        cv_results[name] = {
            "best_cv_pr_auc": float(search.best_score_),
            "best_params": search.best_params_,
        }

    selected_name = max(cv_results, key=lambda name: cv_results[name]["best_cv_pr_auc"])
    selected_model = trained[selected_name]

    oof_probabilities = cross_val_predict(
        selected_model, X_train, y_train, cv=cv, method="predict_proba", n_jobs=-1
    )[:, 1]
    threshold, validation_cost = choose_threshold(y_train, oof_probabilities)

    test_probabilities = selected_model.predict_proba(X_test)[:, 1]
    test_metrics = evaluate(y_test, test_probabilities, threshold)

    artifact = {
        "pipeline": selected_model,
        "threshold": threshold,
        "model_name": selected_name,
        "feature_columns": list(X_train.columns),
    }

    model_path = Path(model_path)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(artifact, model_path)

    report = {
        "selected_model": selected_name,
        "threshold": threshold,
        "validation_cost": validation_cost,
        "false_negative_cost": 5.0,
        "candidates": cv_results,
        "test_metrics": test_metrics,
        "test_rows": len(X_test),
        "train_rows": len(X_train),
    }
    write_report(report, report_path)

    print(f"Selected: {selected_name}")
    print(f"Threshold: {threshold:.4f}")
    print(test_metrics)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default="data/raw/Telco-Customer-Churn.csv")
    parser.add_argument("--model", default="models/churn_pipeline.joblib")
    parser.add_argument("--report", default="artifacts/model_metrics.json")
    args = parser.parse_args()
    train(args.data, args.model, args.report)
