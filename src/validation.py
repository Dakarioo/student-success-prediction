"""Séparation et validation croisée stratifiées avec contrôle des étudiants."""

import time

import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import StratifiedKFold, train_test_split

from src import config


def split_train_test(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Sépare les données stratifiéement et vérifie l’absence d’identifiants partagés."""
    train, test = train_test_split(
        df,
        test_size=config.TEST_SIZE,
        random_state=config.RANDOM_STATE,
        stratify=df[config.TARGET],
    )
    if config.STUDENT_ID in df:
        overlap = set(train[config.STUDENT_ID]) & set(test[config.STUDENT_ID])
        if overlap:
            raise ValueError(f"Identifiants partagés entre train/test : {len(overlap)}")
    return train.copy(), test.copy()


def make_cv(y: pd.Series) -> StratifiedKFold:
    """Retourne les plis stratifiés communs à toutes les configurations."""
    return StratifiedKFold(
        n_splits=config.N_SPLITS, shuffle=True, random_state=config.RANDOM_STATE
    )


def validate_folds(
    X: pd.DataFrame, y: pd.Series, cv: StratifiedKFold
) -> list[tuple[list[int], list[int]]]:
    """Matérialise les plis et vérifie les identifiants de chaque partition."""
    folds = list(cv.split(X, y))
    if config.STUDENT_ID in X:
        ids = X[config.STUDENT_ID].reset_index(drop=True)
        for train_idx, valid_idx in folds:
            if set(ids.iloc[train_idx]) & set(ids.iloc[valid_idx]):
                raise ValueError("Un étudiant apparaît dans train et validation.")
    return folds


def cross_validate_model(name, X, y, folds, *, params=None) -> list[dict]:
    """Évalue un modèle sur les mêmes plis avec métriques complètes et temps d’ajustement."""
    from src.modeling import decode_target, encode_target, make_model

    labels = list(config.TARGET_CLASSES)
    results = []
    for fold_id, (train_idx, valid_idx) in enumerate(folds, start=1):
        model = make_model(name, X, params=params)
        y_train_raw = y.iloc[train_idx]
        y_valid_raw = y.iloc[valid_idx]

        if name == "xgboost":
            y_fit, mapping = encode_target(y_train_raw)
        else:
            y_fit, mapping = y_train_raw, None

        t0 = time.perf_counter()
        model.fit(X.iloc[train_idx], y_fit)
        fit_time_s = time.perf_counter() - t0

        train_pred = model.predict(X.iloc[train_idx])
        valid_pred = model.predict(X.iloc[valid_idx])
        if name == "xgboost":
            train_pred = decode_target(train_pred, mapping)
            valid_pred = decode_target(valid_pred, mapping)

        results.append(
            {
                "model": name,
                "fold": fold_id,
                "f1_macro": f1_score(
                    y_valid_raw, valid_pred, labels=labels, average="macro", zero_division=0
                ),
                "train_f1_macro": f1_score(
                    y_train_raw, train_pred, labels=labels, average="macro", zero_division=0
                ),
                "accuracy": accuracy_score(y_valid_raw, valid_pred),
                "f1_weighted": f1_score(
                    y_valid_raw, valid_pred, labels=labels, average="weighted", zero_division=0
                ),
                "precision_macro": precision_score(
                    y_valid_raw, valid_pred, labels=labels, average="macro", zero_division=0
                ),
                "recall_macro": recall_score(
                    y_valid_raw, valid_pred, labels=labels, average="macro", zero_division=0
                ),
                "fit_time_s": fit_time_s,
                **(params or {}),
            }
        )
    return results


def explicit_search(name, X, y, folds, grid: dict[str, list]) -> pd.DataFrame:
    """Teste chaque combinaison par boucles explicites, sans GridSearchCV."""
    from itertools import product

    keys = list(grid)
    rows = []
    for values in product(*(grid[key] for key in keys)):
        params = dict(zip(keys, values, strict=True))
        rows.extend(cross_validate_model(name, X, y, folds, params=params))
    return pd.DataFrame(rows)
