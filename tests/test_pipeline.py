"""Tests unitaires du pipeline complet sur un jeu synthétique reproductible."""

import numpy as np
import pandas as pd
import pytest

from src import config
from src.evaluation import evaluate_predictions
from src.modeling import decode_target, encode_target, make_model
from src.preprocessing import clean_data, select_features
from src.validation import (
    cross_validate_model,
    explicit_search,
    make_cv,
    split_train_test,
    validate_folds,
)


def _build_synthetic_df(n_rows: int = 60) -> pd.DataFrame:
    """Construit un DataFrame synthétique équilibré sur les trois classes."""
    rng = np.random.default_rng(config.RANDOM_STATE)
    classes = list(config.TARGET_CLASSES)
    targets = [classes[i % len(classes)] for i in range(n_rows)]
    return pd.DataFrame(
        {
            "id_etudiant": [f"ETU_{i:03d}" for i in range(n_rows)],
            "version_export": ["v1"] * n_rows,
            "code_campagne": ["2026"] * n_rows,
            "note_diplome_anterieur": [
                "bad" if i == 0 else str(round(10 + (i % 9), 1)) for i in range(n_rows)
            ],
            "note_admission": [str(round(11 + (i % 7), 1)) for i in range(n_rows)],
            "note_admission_archive": rng.uniform(100, 180, n_rows).round(1),
            "age_inscription": [str(18 + (i % 6)) for i in range(n_rows)],
            "age_inscription_mois": [12 * (18 + (i % 6)) for i in range(n_rows)],
            "niveau_dossier": ["A" if i % 2 == 0 else "B" for i in range(n_rows)],
            "note_moyenne_s1": [str(round(8 + (i % 12), 2)) for i in range(n_rows)],
            "note_moyenne_s2": [str(round(9 + (i % 11), 2)) for i in range(n_rows)],
            "regime_inscription": ["Initial" if i % 3 else "Alternance" for i in range(n_rows)],
            "ue_validees_s2": rng.integers(0, 10, n_rows),
            "statut_academique": targets,
        }
    )


def test_clean_data_deduplicates_and_casts_numeric_text() -> None:
    df = _build_synthetic_df(15)
    df_with_dup = pd.concat([df, df.iloc[[0, 1]]], ignore_index=True)
    cleaned = clean_data(df_with_dup)
    assert len(cleaned) == 15
    assert pd.api.types.is_numeric_dtype(cleaned["note_diplome_anterieur"])
    assert pd.isna(cleaned.iloc[0]["note_diplome_anterieur"])
    assert pd.api.types.is_numeric_dtype(cleaned["note_moyenne_s1"])


def test_select_features_drops_ids_metadata_and_redundant_columns() -> None:
    df = clean_data(_build_synthetic_df(15))
    X, y = select_features(df)
    for forbidden in (
        config.TARGET,
        config.STUDENT_ID,
        "version_export",
        "code_campagne",
        "note_admission_archive",
        "age_inscription_mois",
        "niveau_dossier",
    ):
        assert forbidden not in X.columns
    assert len(y) == len(X) == 15


def test_split_and_folds_prevent_student_overlap() -> None:
    df = clean_data(_build_synthetic_df(60))
    train_df, test_df = split_train_test(df)
    assert len(train_df) == 48
    assert len(test_df) == 12
    assert set(train_df[config.STUDENT_ID]).isdisjoint(test_df[config.STUDENT_ID])

    cv = make_cv(train_df[config.TARGET])
    folds = validate_folds(train_df, train_df[config.TARGET], cv)
    assert len(folds) == config.N_SPLITS
    for train_idx, valid_idx in folds:
        assert set(train_df[config.STUDENT_ID].iloc[train_idx]).isdisjoint(
            train_df[config.STUDENT_ID].iloc[valid_idx]
        )


def test_split_raises_if_duplicate_student_id_crosses_split() -> None:
    df = clean_data(_build_synthetic_df(30))
    df.loc[1, config.STUDENT_ID] = df.loc[0, config.STUDENT_ID]
    with pytest.raises(ValueError, match="Identifiants partagés"):
        for seed_shift in range(10):
            shuffled = df.sample(frac=1, random_state=seed_shift)
            split_train_test(shuffled)


@pytest.mark.parametrize("model_name", ["baseline", "knn", "cart", "random_forest", "xgboost"])
def test_cross_validate_all_required_models(model_name: str) -> None:
    df = clean_data(_build_synthetic_df(60))
    X, y = select_features(df)
    folds = validate_folds(X, y, make_cv(y))
    params = {"n_estimators": 10} if model_name in {"random_forest", "xgboost"} else None
    rows = cross_validate_model(model_name, X, y, folds, params=params)
    assert len(rows) == config.N_SPLITS
    required_keys = {
        "model",
        "fold",
        "f1_macro",
        "train_f1_macro",
        "accuracy",
        "f1_weighted",
        "precision_macro",
        "recall_macro",
        "fit_time_s",
    }
    for row in rows:
        assert required_keys.issubset(row.keys())
        assert 0.0 <= row["f1_macro"] <= 1.0
        assert row["fit_time_s"] >= 0.0


def test_explicit_search_and_target_encoding_roundtrip() -> None:
    df = clean_data(_build_synthetic_df(60))
    X, y = select_features(df)
    folds = validate_folds(X, y, make_cv(y))
    grid_df = explicit_search("cart", X, y, folds, {"max_depth": [2, None]})
    assert len(grid_df) == 2 * config.N_SPLITS
    assert set(grid_df["max_depth"].dropna()) == {2}

    encoded, mapping = encode_target(y)
    assert decode_target(encoded, mapping) == y.tolist()
    assert make_model("knn", X, params={"n_neighbors": 3}) is not None


def test_evaluate_predictions_returns_expected_structure() -> None:
    y_true = list(config.TARGET_CLASSES) * 2
    y_pred = ["Abandon", "En cours", "Diplômé", "Abandon", "Diplômé", "Diplômé"]
    metrics = evaluate_predictions(y_true, y_pred)
    assert set(metrics) >= {
        "accuracy",
        "precision_macro",
        "recall_macro",
        "f1_macro",
        "f1_weighted",
        "report",
        "confusion_matrix",
    }
    assert metrics["confusion_matrix"].shape == (3, 3)
