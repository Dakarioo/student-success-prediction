"""Nettoyage déterministe et pipelines sans fuite de données."""

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src import config

DROP_COLUMNS = (config.STUDENT_ID, "version_export", "code_campagne")
NUMERIC_TEXT_COLUMNS = (
    "note_diplome_anterieur",
    "note_admission",
    "age_inscription",
    "note_moyenne_s1",
    "note_moyenne_s2",
)
REDUNDANT_COLUMNS = ("note_admission_archive", "age_inscription_mois", "niveau_dossier")


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Retire uniquement les copies exactes et convertit les numériques documentées."""
    result = df.drop_duplicates().copy()
    for column in NUMERIC_TEXT_COLUMNS:
        if column in result:
            result[column] = pd.to_numeric(result[column], errors="coerce")
    return result


def select_features(
    df: pd.DataFrame, *, drop_redundant: bool = True
) -> tuple[pd.DataFrame, pd.Series]:
    """Sépare X/y et retire identifiants, métadonnées et doublons de mesure proposés."""
    excluded = [config.TARGET, *DROP_COLUMNS]
    if drop_redundant:
        excluded.extend(REDUNDANT_COLUMNS)
    X = df.drop(columns=[c for c in excluded if c in df])
    return X, df[config.TARGET].copy()


def make_preprocessor(X: pd.DataFrame, *, scale_numeric: bool = True) -> ColumnTransformer:
    """Construit l’imputation et l’encodage à ajuster dans chaque pli."""
    numeric = X.select_dtypes(include="number").columns.tolist()
    categorical = X.columns.difference(numeric).tolist()
    numeric_steps = [("imputer", SimpleImputer(strategy="median"))]
    if scale_numeric:
        numeric_steps.append(("scaler", StandardScaler()))
    numeric_pipeline = Pipeline(numeric_steps)
    categorical_pipeline = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    return ColumnTransformer(
        [
            ("numeric", numeric_pipeline, numeric),
            ("categorical", categorical_pipeline, categorical),
        ]
    )
