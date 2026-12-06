from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "customers.csv"
MODEL_PATH = ROOT / "models" / "churn_model.joblib"
PREDICTIONS_PATH = ROOT / "outputs" / "test_predictions.csv"

NUMERIC_FEATURES = ["tenure_months", "monthly_charges", "support_tickets"]
CATEGORICAL_FEATURES = ["contract_type"]
TARGET = "churn"


def build_pipeline() -> Pipeline:
    """Create preprocessing and classification steps in one reproducible pipeline."""
    preprocessing = ColumnTransformer(
        transformers=[
            ("numeric", StandardScaler(), NUMERIC_FEATURES),
            ("categorical", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
        ]
    )
    return Pipeline(
        steps=[
            ("preprocessing", preprocessing),
            ("classifier", LogisticRegression(max_iter=1000, random_state=42)),
        ]
    )


def load_dataset(path: Path = DATA_PATH) -> pd.DataFrame:
    data = pd.read_csv(path)
    required = set(NUMERIC_FEATURES + CATEGORICAL_FEATURES + [TARGET])
    missing = required.difference(data.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {sorted(missing)}")
    if data[TARGET].isna().any():
        raise ValueError("Target column contains missing values.")
    return data


def train_and_evaluate(data: pd.DataFrame):
    features = data[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    target = data[TARGET]
    x_train, x_test, y_train, y_test = train_test_split(
        features, target, test_size=0.25, random_state=42, stratify=target
    )
    model = build_pipeline()
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    PREDICTIONS_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)

    results = x_test.copy()
    results["actual_churn"] = y_test.to_numpy()
    results["predicted_churn"] = predictions
    results.to_csv(PREDICTIONS_PATH, index=False)

    print(f"Test accuracy: {accuracy_score(y_test, predictions):.2f}")
    print("\nClassification report:")
    print(classification_report(y_test, predictions, zero_division=0))
    print("Confusion matrix:")
    print(confusion_matrix(y_test, predictions))
    print(f"\nSaved model: {MODEL_PATH.relative_to(ROOT)}")
    print(f"Saved predictions: {PREDICTIONS_PATH.relative_to(ROOT)}")
    return model, results


def main() -> None:
    train_and_evaluate(load_dataset())


if __name__ == "__main__":
    main()
