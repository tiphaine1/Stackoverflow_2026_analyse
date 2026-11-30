from pathlib import Path
from urllib.request import urlretrieve

import pandas as pd
import streamlit as st


# Chemin racine du projet
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Dossier contenant les données
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Chemins des fichiers CSV
SURVEY_FILE = DATA_DIR / "survey_results_public_2026.csv"
SCHEMA_FILE = DATA_DIR / "survey_results_schema_2026.csv"

# Fichiers hébergés sur Hugging Face (dépôt public)
HF_BASE_URL = (
    "https://huggingface.co/datasets/tiphaine2026/"
    "stackoverflow-survey-2026/resolve/main"
)
SURVEY_URL = f"{HF_BASE_URL}/survey_results_public_2026.csv"
SCHEMA_URL = f"{HF_BASE_URL}/survey_results_schema_2026.csv"


def _ensure_file(local_path: Path, url: str) -> None:
    """Télécharge le fichier depuis Hugging Face uniquement s'il est absent en local."""
    if local_path.exists():
        return

    try:
        urlretrieve(url, local_path)
    except Exception as exc:
        # Nettoie un éventuel fichier incomplet après un téléchargement interrompu.
        if local_path.exists():
            local_path.unlink()
        raise RuntimeError(
            f"Impossible de télécharger {local_path.name} depuis Hugging Face. "
            "Vérifie que le fichier est bien présent dans le Dataset public."
        ) from exc



@st.cache_data(show_spinner="Chargement des données Stack Overflow 2026...")
def load_survey_data():
    """Charge le sondage et son schéma depuis les fichiers locaux ou Hugging Face."""
    _ensure_file(SURVEY_FILE, SURVEY_URL)
    _ensure_file(SCHEMA_FILE, SCHEMA_URL)



    survey = pd.read_csv(SURVEY_FILE, low_memory=False)
    schema = pd.read_csv(SCHEMA_FILE)

    return survey, schema
