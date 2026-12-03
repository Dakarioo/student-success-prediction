"""Diagnostics non destructifs pour l’audit des données."""

import pandas as pd

from src import config

NUMERIC_TEXT_CANDIDATES = (
    "note_diplome_anterieur",
    "note_admission",
    "age_inscription",
    "note_moyenne_s1",
    "note_moyenne_s2",
)


def structure(df: pd.DataFrame) -> pd.DataFrame:
    """Résumé de structure et de complétude par variable."""
    return pd.DataFrame(
        {
            "dtype": df.dtypes.astype(str),
            "non_null": df.notna().sum(),
            "missing": df.isna().sum(),
            "missing_pct": (df.isna().mean() * 100).round(2),
            "n_unique": df.nunique(dropna=True),
        }
    ).rename_axis("variable")


def class_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """Effectifs et proportions de la cible."""
    counts = df[config.TARGET].value_counts(dropna=False)
    return pd.DataFrame({"count": counts, "proportion": counts / len(df)})


def duplicate_summary(df: pd.DataFrame) -> dict[str, int]:
    """Compte les lignes et identifiants dupliqués."""
    repeated = df[config.STUDENT_ID].duplicated(keep=False).sum() if config.STUDENT_ID in df else 0
    return {"duplicate_rows": int(df.duplicated().sum()), "rows_with_repeated_id": int(repeated)}


def numeric_as_text(df: pd.DataFrame) -> list[str]:
    """Repère les variables numériques attendues stockées en texte."""
    return [c for c in NUMERIC_TEXT_CANDIDATES if c in df and pd.api.types.is_string_dtype(df[c])]


def consistency_issues(df: pd.DataFrame) -> pd.DataFrame:
    """Compte les dépassements des UE inscrites par les UE créditées ou validées."""
    checks = []
    for semester in ("s1", "s2"):
        enrolled = f"ue_inscrites_{semester}"
        for measure in ("creditees", "validees"):
            column = f"ue_{measure}_{semester}"
            if enrolled in df and column in df:
                checks.append(
                    {
                        "check": f"{column} > {enrolled}",
                        "count": int(df[column].gt(df[enrolled]).sum()),
                    }
                )
    return pd.DataFrame(checks).set_index("check")


def domain_issues(df: pd.DataFrame) -> pd.DataFrame:
    """Compte les valeurs hors des domaines numériques documentés."""
    checks = []
    for column in df.select_dtypes(include="number"):
        invalid = pd.Series(False, index=df.index)
        if column.startswith(("ue_", "nb_evaluations_")):
            invalid = df[column].lt(0) | (df[column].notna() & df[column].mod(1).ne(0))
        elif column.startswith("note_moyenne_"):
            invalid = df[column].lt(0) | df[column].gt(20)
        elif column == "note_admission_archive":
            invalid = df[column].lt(0) | df[column].gt(200)
        if invalid.any():
            checks.append({"variable": column, "count": int(invalid.sum())})
    return pd.DataFrame(checks).set_index("variable") if checks else pd.DataFrame(columns=["count"])


def duplicate_id_conflicts(df: pd.DataFrame) -> pd.DataFrame:
    """Identifie les identifiants associés à plusieurs statuts."""
    if config.STUDENT_ID not in df or config.TARGET not in df:
        return pd.DataFrame(columns=["n_rows", "n_statuses"])
    grouped = df.groupby(config.STUDENT_ID, dropna=False)[config.TARGET].agg(["size", "nunique"])
    return grouped.loc[grouped["nunique"] > 1].rename(
        columns={"size": "n_rows", "nunique": "n_statuses"}
    )
