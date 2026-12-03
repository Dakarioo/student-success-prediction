"""Pipelines des modèles demandés par la SAÉ."""

from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

from src import config
from src.preprocessing import make_preprocessor


def encode_target(y):
    """Encode la cible dans un ordre stable, nécessaire à XGBoost."""
    mapping = {label: index for index, label in enumerate(config.TARGET_CLASSES)}
    unknown = set(y.dropna().unique()) - set(mapping)
    if unknown:
        raise ValueError(f"Classes cibles inattendues : {unknown}")
    return y.map(mapping), mapping


def decode_target(encoded, mapping=None):
    """Restaure les libellés de classes après prédiction XGBoost."""
    mapping = mapping or {label: index for index, label in enumerate(config.TARGET_CLASSES)}
    reverse = {index: label for label, index in mapping.items()}
    return [reverse[int(value)] for value in encoded]


def make_model(name: str, X, *, params: dict | None = None):
    """Construit un classifieur de base dans un pipeline sans fuite."""
    params = params or {}
    models = {
        "baseline": DummyClassifier(strategy="most_frequent"),
        "knn": KNeighborsClassifier(n_neighbors=params.get("n_neighbors", 5)),
        "cart": DecisionTreeClassifier(
            max_depth=params.get("max_depth"), random_state=config.RANDOM_STATE
        ),
        "random_forest": RandomForestClassifier(
            n_estimators=params.get("n_estimators", 200),
            random_state=config.RANDOM_STATE,
            n_jobs=-1,
        ),
        "xgboost": XGBClassifier(
            n_estimators=params.get("n_estimators", 100),
            random_state=config.RANDOM_STATE,
            eval_metric="mlogloss",
            n_jobs=-1,
        ),
    }
    if name not in models:
        raise ValueError(f"Modèle inconnu : {name}")
    return Pipeline(
        [
            ("preprocessor", make_preprocessor(X, scale_numeric=name == "knn")),
            ("model", models[name]),
        ]
    )
