"""Configuration centrale du projet."""

from pathlib import Path
from typing import Final

PROJECT_ROOT: Final[Path] = Path(__file__).resolve().parents[1]

DATA_DIR: Final[Path] = PROJECT_ROOT / "data"
DATA_RAW_DIR: Final[Path] = DATA_DIR / "raw"
DATA_INTERIM_DIR: Final[Path] = DATA_DIR / "interim"
DATA_PROCESSED_DIR: Final[Path] = DATA_DIR / "processed"
NOTEBOOKS_DIR: Final[Path] = PROJECT_ROOT / "notebooks"
REPORTS_DIR: Final[Path] = PROJECT_ROOT / "reports"
FIGURES_DIR: Final[Path] = REPORTS_DIR / "figures"
TABLES_DIR: Final[Path] = REPORTS_DIR / "tables"
MODELS_DIR: Final[Path] = PROJECT_ROOT / "models"
OUTPUTS_DIR: Final[Path] = PROJECT_ROOT / "outputs"

RAW_DATA_FILENAME: Final[str] = "parcours_etudiants.csv"
RAW_DATA_PATH: Final[Path] = DATA_RAW_DIR / RAW_DATA_FILENAME
CSV_SEPARATOR: Final[str] = ","
CSV_ENCODING: Final[str] = "utf-8-sig"

TARGET: Final[str] = "statut_academique"
STUDENT_ID: Final[str] = "id_etudiant"
TARGET_CLASSES: Final[tuple[str, ...]] = ("Abandon", "En cours", "Diplômé")

RANDOM_STATE: Final[int] = 42
TEST_SIZE: Final[float] = 0.20
N_SPLITS: Final[int] = 5
