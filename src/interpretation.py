"""Interprétation prudente des variables d’un pipeline à arbres."""

import pandas as pd
from sklearn.inspection import permutation_importance


def permutation_importances(
    model, X: pd.DataFrame, y: pd.Series, *, scoring="f1_macro", n_repeats=10, random_state=42
) -> pd.DataFrame:
    """Calcule l’importance par permutation sur des observations non utilisées à l’ajustement."""
    result = permutation_importance(
        model,
        X,
        y,
        scoring=scoring,
        n_repeats=n_repeats,
        random_state=random_state,
        n_jobs=-1,
    )
    return pd.DataFrame(
        {
            "feature": X.columns,
            "importance_mean": result.importances_mean,
            "importance_std": result.importances_std,
        }
    ).sort_values("importance_mean", ascending=False)
