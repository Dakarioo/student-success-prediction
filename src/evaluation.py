"""Métriques multiclasse et évaluation finale."""

import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

from src import config


def evaluate_predictions(y_true, y_pred) -> dict:
    """Calcule les métriques globales, par classe et matrice de confusion."""
    labels = list(config.TARGET_CLASSES)
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision_macro": precision_score(
            y_true, y_pred, labels=labels, average="macro", zero_division=0
        ),
        "recall_macro": recall_score(
            y_true, y_pred, labels=labels, average="macro", zero_division=0
        ),
        "f1_macro": f1_score(y_true, y_pred, labels=labels, average="macro", zero_division=0),
        "f1_weighted": f1_score(y_true, y_pred, labels=labels, average="weighted", zero_division=0),
        "report": classification_report(
            y_true, y_pred, labels=labels, zero_division=0, output_dict=True
        ),
        "confusion_matrix": confusion_matrix(y_true, y_pred, labels=labels),
    }


def summarize_cv(rows: list[dict]) -> pd.DataFrame:
    """Résume les scores par configuration avec moyenne et écart-type."""
    return pd.DataFrame(rows).groupby("model")["f1_macro"].agg(["mean", "std", "count"])
