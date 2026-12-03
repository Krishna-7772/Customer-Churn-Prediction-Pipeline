from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split

TARGET = "Churn"
DROP_COLUMNS = ["customerID"]


def load_data(path: str | Path) -> tuple[pd.DataFrame, pd.Series]:
    frame = pd.read_csv(path)
    required = {TARGET, "tenure", "MonthlyCharges", "TotalCharges"}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    frame = frame.drop(columns=[column for column in DROP_COLUMNS if column in frame.columns])
    frame["TotalCharges"] = pd.to_numeric(frame["TotalCharges"], errors="coerce")
    frame[TARGET] = frame[TARGET].str.strip().map({"Yes": 1, "No": 0})
    if frame[TARGET].isna().any():
        raise ValueError("Churn contains values other than Yes/No")

    X = frame.drop(columns=[TARGET])
    y = frame[TARGET].astype(int)
    return X, y


def make_split(path: str | Path, test_size: float = 0.2, random_state: int = 42):
    X, y = load_data(path)
    return train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )
