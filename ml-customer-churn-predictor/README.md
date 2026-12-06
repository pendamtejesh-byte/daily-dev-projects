# Customer Churn Prediction

A beginner-friendly machine learning project that predicts whether a customer may leave a subscription service using Python and scikit-learn.

## What it does
- Loads a small, clearly labelled sample customer dataset.
- Separates input features from the churn target.
- Splits data into training and test sets.
- Builds a preprocessing + Logistic Regression pipeline.
- Reports accuracy, precision, recall and a confusion matrix.
- Saves the trained model and test predictions.

## Project structure
```
ml-customer-churn-predictor/
├── data/customers.csv
├── models/.gitkeep
├── outputs/.gitkeep
├── src/train.py
├── tests/test_train.py
├── requirements.txt
└── README.md
```

## Setup
Python 3.10 or newer is recommended.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Run
From this project directory:

```bash
python -m src.train
python -m unittest discover -s tests -v
```

The script creates `models/churn_model.joblib` and `outputs/test_predictions.csv`.

## Dataset
The included CSV is synthetic sample data for learning only. It is not real customer information and is not suitable for business decisions.

## Model notes
Logistic Regression is used because it is a simple, interpretable baseline for binary classification. The preprocessing pipeline scales numeric columns and one-hot encodes the contract type. A fixed random seed makes the split reproducible.

Accuracy alone can be misleading, especially when classes are imbalanced. Review precision, recall and the confusion matrix as well. This small dataset is for demonstrating the workflow, not for claiming production-grade performance.

## Commit message
`Build beginner customer churn prediction pipeline`
