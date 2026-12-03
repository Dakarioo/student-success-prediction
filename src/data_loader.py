"""Chargement des données brutes."""

from pathlib import Path

import pandas as pd

from src import config


def get_raw_data_path() -> Path:
    """Retourne le chemin attendu du CSV source."""
    return config.RAW_DATA_PATH


def load_raw_data(path: Path | str | None = None) -> pd.DataFrame:
    """Charge un CSV virgule encodé en UTF-8 avec BOM."""
    csv_path = Path(path) if path is not None else get_raw_data_path()
    if not csv_path.is_file():
        raise FileNotFoundError(
            f"Fichier de données introuvable : {csv_path}\n"
            f"Téléchargez '{config.RAW_DATA_FILENAME}' depuis Moodle et placez-le dans "
            "'data/raw/' (voir data/README.md). Le fichier n'est pas versionné."
        )
    return pd.read_csv(csv_path, sep=config.CSV_SEPARATOR, encoding=config.CSV_ENCODING)
