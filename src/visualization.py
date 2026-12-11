"""Harmonisation des visualisations — toutes missions."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from src import config

CLASS_PALETTE: dict[str, str] = {
    "Abandon": "#D55E00",
    "En cours": "#E69F00",
    "Diplômé": "#0072B2",
}


def apply_theme() -> None:
    """Applique un thème graphique sobre et lisible pour toutes les figures."""
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "figure.figsize": (9, 5),
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
            "axes.labelsize": 11,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
            "legend.fontsize": 10,
            "figure.dpi": 110,
        }
    )


def _save_figure(fig: plt.Figure, save_path: Path | None) -> None:
    if save_path is not None:
        save_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save_path, dpi=150, bbox_inches="tight")


def plot_class_distribution(
    class_counts: pd.DataFrame, *, save_path: Path | None = None
) -> plt.Figure:
    """Trace la répartition des effectifs et pourcentages par classe cible."""
    ordered = class_counts.reindex(list(config.TARGET_CLASSES)).dropna(how="all")
    colors = [CLASS_PALETTE.get(cls, "#4C72B0") for cls in ordered.index]

    fig, ax = plt.subplots(figsize=(8, 4.8))
    bars = ax.bar(ordered.index, ordered["count"], color=colors, edgecolor="#222222", linewidth=0.6)
    max_count = ordered["count"].max()
    for bar, (_, row) in zip(bars, ordered.iterrows(), strict=True):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + max_count * 0.02,
            f"{int(row['count'])} ({row['proportion']:.1%})",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
        )
    ax.set_ylim(0, max_count * 1.15)
    ax.set_title("Répartition des statuts académiques")
    ax.set_xlabel("Statut académique")
    ax.set_ylabel("Nombre d’étudiants")
    fig.tight_layout()
    _save_figure(fig, save_path)
    return fig


def plot_validation_curve(
    search_df: pd.DataFrame,
    param_col: str,
    *,
    title: str,
    xlabel: str,
    save_path: Path | None = None,
) -> plt.Figure:
    """Trace le F1 macro en validation (moyenne ± écart-type) et en apprentissage."""
    summary = (
        search_df.groupby(param_col, dropna=False)
        .agg(
            valid_mean=("f1_macro", "mean"),
            valid_std=("f1_macro", "std"),
            train_mean=("train_f1_macro", "mean"),
        )
        .reset_index()
    )
    summary["_is_na"] = summary[param_col].isna()
    summary = summary.sort_values(["_is_na", param_col], na_position="last").reset_index(drop=True)
    labels = [
        "Illimitée" if pd.isna(val) else str(int(val) if float(val).is_integer() else val)
        for val in summary[param_col]
    ]
    x = np.arange(len(labels))

    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    ax.errorbar(
        x,
        summary["valid_mean"],
        yerr=summary["valid_std"].fillna(0),
        marker="o",
        linewidth=2,
        capsize=4,
        color="#0072B2",
        label="Validation (moyenne ± écart-type)",
    )
    ax.plot(
        x,
        summary["train_mean"],
        marker="s",
        linestyle="--",
        linewidth=1.8,
        color="#D55E00",
        label="Apprentissage (moyenne)",
    )
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("F1-score macro")
    ax.legend(loc="best")
    fig.tight_layout()
    _save_figure(fig, save_path)
    return fig


def plot_model_comparison(
    summary_df: pd.DataFrame,
    *,
    metrics: tuple[str, ...] = ("f1_macro", "accuracy", "f1_weighted"),
    title: str = "Comparaison des modèles optimisés en validation croisée",
    save_path: Path | None = None,
) -> plt.Figure:
    """Compare les modèles retenus selon plusieurs métriques en barres groupées."""
    melted = summary_df[list(metrics)].reset_index().melt(
        id_vars=summary_df.index.name or "index",
        var_name="metric",
        value_name="score",
    )
    id_col = melted.columns[0]
    fig, ax = plt.subplots(figsize=(9.5, 5))
    sns.barplot(
        data=melted,
        x=id_col,
        y="score",
        hue="metric",
        palette=["#0072B2", "#009E73", "#E69F00"][: len(metrics)],
        ax=ax,
    )
    ax.set_ylim(0, 1.0)
    ax.set_title(title)
    ax.set_xlabel("Modèle")
    ax.set_ylabel("Score moyen (5 plis)")
    ax.legend(title="Métrique")
    fig.tight_layout()
    _save_figure(fig, save_path)
    return fig


def plot_confusion_matrix(
    cm: np.ndarray,
    *,
    labels: tuple[str, ...] = config.TARGET_CLASSES,
    title: str = "Matrice de confusion sur le jeu de test",
    save_path: Path | None = None,
) -> plt.Figure:
    """Affiche la matrice de confusion annotée (effectifs et taux par classe réelle)."""
    cm_array = np.asarray(cm)
    row_sums = cm_array.sum(axis=1, keepdims=True)
    pct = np.divide(
        cm_array,
        row_sums,
        out=np.zeros_like(cm_array, dtype=float),
        where=row_sums > 0,
    )
    annot = np.array(
        [
            [f"{int(cm_array[i, j])}\n({pct[i, j]:.1%})" for j in range(cm_array.shape[1])]
            for i in range(cm_array.shape[0])
        ]
    )

    fig, ax = plt.subplots(figsize=(7, 5.5))
    sns.heatmap(
        cm_array,
        annot=annot,
        fmt="",
        cmap="Blues",
        xticklabels=list(labels),
        yticklabels=list(labels),
        cbar_kws={"label": "Effectif"},
        ax=ax,
    )
    ax.set_title(title)
    ax.set_xlabel("Statut prédit")
    ax.set_ylabel("Statut réel")
    fig.tight_layout()
    _save_figure(fig, save_path)
    return fig


def plot_feature_importances(
    df: pd.DataFrame,
    feature_col: str,
    value_col: str,
    *,
    std_col: str | None = None,
    title: str = "Variables les plus importantes",
    top_n: int = 15,
    save_path: Path | None = None,
) -> plt.Figure:
    """Trace les principales importances de variables en barres horizontales."""
    top = df.sort_values(value_col, ascending=False).head(top_n).iloc[::-1]
    xerr = top[std_col].values if std_col and std_col in top else None

    fig, ax = plt.subplots(figsize=(9, max(4.5, 0.35 * len(top) + 1.5)))
    ax.barh(
        top[feature_col].astype(str),
        top[value_col],
        xerr=xerr,
        color="#0072B2",
        alpha=0.88,
        capsize=3,
    )
    ax.set_title(title)
    ax.set_xlabel("Importance")
    ax.set_ylabel("Variable")
    fig.tight_layout()
    _save_figure(fig, save_path)
    return fig
