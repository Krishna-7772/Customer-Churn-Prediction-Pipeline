import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin


class FeatureEngineer(BaseEstimator, TransformerMixin):
    """Add leakage-safe customer churn features."""

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        frame = X.copy()

        tenure = pd.to_numeric(frame["tenure"], errors="coerce").fillna(0)
        total_charges = pd.to_numeric(frame["TotalCharges"], errors="coerce")

        frame["tenure_group"] = pd.cut(
            tenure,
            bins=[-1, 12, 24, 48, 72],
            labels=["New", "Growing", "Established", "Long-term"],
        ).astype(str)
        frame["average_monthly_spend"] = (total_charges / tenure.clip(lower=1)).replace(
            [np.inf, -np.inf], np.nan
        )

        service_columns = [
            "PhoneService", "MultipleLines", "InternetService", "OnlineSecurity",
            "OnlineBackup", "DeviceProtection", "TechSupport", "StreamingTV",
            "StreamingMovies",
        ]
        available = [column for column in service_columns if column in frame.columns]
        frame["service_count"] = frame[available].apply(
            lambda row: sum(str(value).lower() not in {"no", "no internet service", "no phone service"}
                            for value in row), axis=1
        )
        return frame
