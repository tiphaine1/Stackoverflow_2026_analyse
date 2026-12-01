"""Tests de la logique de l'axe 1 : Utilisation de l'IA (src/axes/axe_1.py)."""
import sys
from pathlib import Path

import pandas as pd
import pytest

# Racine du projet (dossier qui contient src/) pour que « from src... » fonctionne partout.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.axes.axe_1 import (  # noqa: E402
    calculer_taux_adoption_aiuse,
    calculer_taux_sentiment_favorable_ai,
    calculer_taux_usage_quotidien_ai,
    filtrer_tranches_age,
    preparer_aidaily,
    preparer_aiuse,
    preparer_frequences_ai,
    preparer_sentiment_ai,
)

ORGA_OUTILS_APPROUVES = "My organization provides approved AI tools and guidance for how to use them"
ORGA_FACULTATIF = "AI use is mostly optional and left up to individuals"
ORGA_N_UTILISE_PAS = "My organization does not currently use AI tools or agents for work"


# ---------------------------------------------------------------- indicateurs

def test_taux_adoption_aiuse():
    df = pd.DataFrame({"AIUse": [
        ORGA_OUTILS_APPROUVES, ORGA_OUTILS_APPROUVES, ORGA_FACULTATIF,
        ORGA_N_UTILISE_PAS, "Not sure", None,
    ]})
    # 5 réponses valides (la valeur manquante est ignorée) ; 3 organisations utilisent l'IA.
    assert calculer_taux_adoption_aiuse(df) == 60.0


def test_taux_adoption_aiuse_ignore_les_espaces_autour_des_valeurs():
    df = pd.DataFrame({"AIUse": [" Not sure ", ORGA_FACULTATIF + " "]})
    assert calculer_taux_adoption_aiuse(df) == 50.0


def test_taux_usage_quotidien_au_moins_une_heure():
    df = pd.DataFrame({"AIDaily": [
        "4+ hours/day", "2-4 hours/day", "1-2 hours/day",
        "<1 hour every day", "<1 hour and not every day", None,
    ]})
    # 3 réponses sur 5 valides correspondent à au moins 1 h par jour.
    assert calculer_taux_usage_quotidien_ai(df) == 60.0


def test_taux_sentiment_favorable_exclut_ne_sait_pas_et_manquants():
    df = pd.DataFrame({"AISentiment": [
        "Very favorable", "Very favorable", "Somewhat favorable", "Neutral",
        "Somewhat unfavorable", "Very unfavorable", "Not sure", "Not sure", None,
    ]})
    # 6 opinions exprimées (hors « Not sure » et manquant), dont 3 favorables.
    assert calculer_taux_sentiment_favorable_ai(df) == 50.0


# ------------------------------------------------------- tableaux des graphiques

def test_preparer_aiuse_traduit_et_calcule_les_parts():
    df = pd.DataFrame({"AIUse": [ORGA_OUTILS_APPROUVES] * 3 + ["Not sure"]})
    table = preparer_aiuse(df)
    assert list(table.columns) == ["Categorie", "Effectif", "Pourcentage"]
    lignes = table.set_index("Categorie")
    assert lignes.loc["Mon organisation fournit des outils IA approuvés et des recommandations", "Effectif"] == 3
    assert lignes.loc["Ne sait pas", "Pourcentage"] == pytest.approx(25.0)


def test_preparer_aidaily_traduit_les_categories():
    df = pd.DataFrame({"AIDaily": ["4+ hours/day", "4+ hours/day", "<1 hour every day"]})
    table = preparer_aidaily(df)
    assert set(table["Categorie"]) == {"4 heures ou plus par jour", "Moins d'1 heure chaque jour"}
    assert table["Effectif"].sum() == 3
    assert table["Pourcentage"].sum() == pytest.approx(100, abs=0.05)


def test_preparer_sentiment_traduit_les_categories():
    df = pd.DataFrame({"AISentiment": ["Very favorable", "Neutral", "Not sure", "Very favorable"]})
    table = preparer_sentiment_ai(df)
    assert set(table["Categorie"]) == {"Très favorable", "Neutre", "Ne sait pas"}
    assert table.set_index("Categorie").loc["Très favorable", "Effectif"] == 2


def test_preparer_frequences_ai_un_bloc_par_outil_et_somme_100():
    df = pd.DataFrame({
        "AIFreq_1": ["Daily", "Daily", "Weekly", None],
        "AIFreq_2": ["Monthly or Infrequent", None, None, None],
        "AIFreq_3": [None, None, None, None],          # aucun répondant : l'outil est absent
        "AIFreq_4": ["Weekly", None, None, None],
    })
    freq = preparer_frequences_ai(df)
    assert set(freq["Outil"]) == {"Assistants de codage IA", "Chats IA généralistes", "Outils IA internes"}
    assert "Mensuel ou occasionnel" in set(freq["Categorie"])
    codage = freq[freq["Outil"] == "Assistants de codage IA"].set_index("Categorie")
    assert codage.loc["Quotidien", "Effectif"] == 2
    assert codage.loc["Quotidien", "Pourcentage"] == pytest.approx(66.67, abs=0.01)
    for _, groupe in freq.groupby("Outil"):
        assert groupe["Pourcentage"].sum() == pytest.approx(100, abs=0.05)


def test_les_fonctions_ne_modifient_pas_le_dataframe_d_entree():
    df = pd.DataFrame({
        "AIUse": [ORGA_FACULTATIF, "Not sure"],
        "AIDaily": ["4+ hours/day", None],
        "AISentiment": ["Very favorable", "Not sure"],
        "AIFreq_1": ["Daily", None], "AIFreq_2": [None, None], "AIFreq_3": [None, None], "AIFreq_4": [None, None],
    })
    avant = df.copy()
    preparer_aiuse(df)
    preparer_aidaily(df)
    preparer_sentiment_ai(df)
    preparer_frequences_ai(df)
    calculer_taux_adoption_aiuse(df)
    pd.testing.assert_frame_equal(df, avant)


# ---------------------------------------------------------------- filtre tranche d'âge

def test_filtrer_tranches_age():
    df = pd.DataFrame({"Age": ["18-24 years old", "25-34 years old", "25-34 years old", "65 years or older"]})
    resultat = filtrer_tranches_age(df, ["25-34 ans", "65 ans et plus"])
    assert list(resultat["Age"]) == ["25-34 years old", "25-34 years old", "65 years or older"]


def test_filtrer_tranches_age_liste_vide_garde_tout():
    df = pd.DataFrame({"Age": ["18-24 years old", "25-34 years old"]})
    assert len(filtrer_tranches_age(df, [])) == 2
    assert len(df) == 2  # l'entrée n'est pas modifiée
