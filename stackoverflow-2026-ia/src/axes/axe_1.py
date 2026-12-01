#Axe 1 — Utilisation de l'IA 

import pandas as pd

from src.harmonisation import preparer_donnees_categorielle
TRADUCTIONS_AIUSE = {
    "AI use is mostly optional and left up to individuals":
        "L'utilisation de l'IA est facultative et laissée au choix des individus",

    "My organization provides approved AI tools and guidance for how to use them":
        "Mon organisation fournit des outils IA approuvés et des recommandations",

    "Some teams actively encourage AI use, but practices vary across the organization":
        "Certaines équipes encouragent l'IA, mais les pratiques varient",

    "My organization expects some employees to use AI tools for certain types of work":
        "L'utilisation de l'IA est attendue pour certains travaux",

    "My organization measures or evaluates AI use as part of employee or team performance":
        "L'utilisation de l'IA est mesurée dans la performance des équipes",

    "My organization does not currently use AI tools or agents for work":
        "Mon organisation n'utilise actuellement pas l'IA",

    "Not sure":
        "Ne sait pas"
}
TRADUCTIONS_AIDAILY = {
    "4+ hours/day": "4 heures ou plus par jour",
    "2-4 hours/day": "2 à 4 heures par jour",
    "1-2 hours/day": "1 à 2 heures par jour",
    "<1 hour every day": "Moins d'1 heure chaque jour",
    "<1 hour and not every day": "Moins d'1 heure, pas tous les jours"
}
TRADUCTIONS_AIFREQ = {
    "Daily": "Quotidien",
    "Weekly": "Hebdomadaire",
    "Monthly or Infrequent": "Mensuel ou occasionnel"
}

TRADUCTIONS_SENTIMENT = {
    "Very favorable": "Très favorable",
    "Somewhat favorable": "Plutôt favorable",
    "Neutral": "Neutre",
    "Somewhat unfavorable": "Plutôt défavorable",
    "Very unfavorable": "Très défavorable",
    "Not sure": "Ne sait pas"
}

def preparer_aiuse(df: pd.DataFrame) -> pd.DataFrame:
#Prépare les données du graphique sur le niveau d'adoptionde l'IA dans les organisations.
#Entrée : DataFrame du sondage 2026
#Sortie : tableau avec les catégories effectifs et pourcentages


    donnees = preparer_donnees_categorielle(df, "AIUse")

    donnees["Categorie"] = donnees["Categorie"].replace(
        TRADUCTIONS_AIUSE
    )

    return donnees
def preparer_aidaily(df: pd.DataFrame) -> pd.DataFrame:
    # Prépare les données du graphique sur le temps d'utilisation quotidienne de l'IA.
    # Entrée : DataFrame du sondage 2026
    # Sortie : tableau avec catégories, effectifs et pourcentages

    donnees = preparer_donnees_categorielle(df, "AIDaily")

    donnees["Categorie"] = donnees["Categorie"].replace(
        TRADUCTIONS_AIDAILY
    )

    return donnees
def preparer_frequences_ai(df: pd.DataFrame) -> pd.DataFrame:
    # Prépare les fréquences d'utilisation des différents outils d'IA.
    # Entrée : DataFrame du sondage 2026
    # Sortie : tableau regroupant les outils et leurs fréquences.

    outils = {
        "AIFreq_1": "Assistants de codage IA",
        "AIFreq_2": "Chats IA généralistes",
        "AIFreq_3": "Agents IA / workflows",
        "AIFreq_4": "Outils IA internes"
    }

    resultats = []

    for colonne, nom_outil in outils.items():

        donnees = preparer_donnees_categorielle(df, colonne)

        donnees["Categorie"] = donnees["Categorie"].replace(
            TRADUCTIONS_AIFREQ
        )

        donnees["Outil"] = nom_outil

        resultats.append(donnees)

    tableau_final = pd.concat(resultats, ignore_index=True)

    return tableau_final

def calculer_taux_adoption_aiuse(df: pd.DataFrame) -> float:
#Calcule le pourcentage de répondants dont l'organisation utilise l'IA Exclut les réponses Organisation n'utilisant pas l'IA et Ne sait pas

    reponses = df["AIUse"].dropna().astype(str).str.strip()

    exclusions = [
        "My organization does not currently use AI tools or agents for work",
        "Not sure"
    ]

    total_valides = len(reponses)

    reponses_utilisation = reponses[~reponses.isin(exclusions)]

    total_utilisation = len(reponses_utilisation)

    taux = (total_utilisation / total_valides) * 100

    return round(taux, 2)

def calculer_taux_usage_quotidien_ai(df: pd.DataFrame) -> float:
#Calcule la part des répondants utilisant l'IA au moins une heure par jour.
#Entrée : DataFrame du sondage 2026
#Sortie : pourcentage d'utilisation quotidienne d'au moins 1 heure

    reponses = df["AIDaily"].dropna().astype(str).str.strip()

    categories_au_moins_1h = [
        "1-2 hours/day",
        "2-4 hours/day",
        "4+ hours/day"
    ]

    total_valides = len(reponses)

    utilisateurs_au_moins_1h = reponses[
        reponses.isin(categories_au_moins_1h)
    ]

    total_utilisateurs = len(utilisateurs_au_moins_1h)

    taux = (total_utilisateurs / total_valides) * 100

    return round(taux, 2)

def calculer_taux_sentiment_favorable_ai(df: pd.DataFrame) -> float:
    # Calcule la part des répondants ayant une opinion favorable de l'IA.
    # Exclut les réponses "Not sure" et les valeurs manquantes.

    reponses = df["AISentiment"].dropna().astype(str).str.strip()

    categories_favorables = [
        "Very favorable",
        "Somewhat favorable"
    ]

    categories_exclues = [
        "Not sure"
    ]

    reponses_exprimees = reponses[
        ~reponses.isin(categories_exclues)
    ]

    total_valides = len(reponses_exprimees)

    reponses_favorables = reponses_exprimees[
        reponses_exprimees.isin(categories_favorables)
    ]

    total_favorable = len(reponses_favorables)

    taux = (total_favorable / total_valides) * 100

    return round(taux, 2)
def preparer_sentiment_ai(df: pd.DataFrame) -> pd.DataFrame:
    # Prépare les données sur l'attitude des développeurs envers l'IA.
    # Entrée : DataFrame du sondage 2026
    # Sortie : tableau avec catégories, effectifs et pourcentages.

    donnees = preparer_donnees_categorielle(df, "AISentiment")

    donnees["Categorie"] = donnees["Categorie"].replace(
        TRADUCTIONS_SENTIMENT
    )

    return donnees


# Tranches d'âge de l'enquête (colonne Age), avec leur libellé français, dans l'ordre d'affichage
TRANCHES_AGE = {
    "Under 18 years old": "Moins de 18 ans",
    "18-24 years old": "18-24 ans",
    "25-34 years old": "25-34 ans",
    "35-44 years old": "35-44 ans",
    "45-54 years old": "45-54 ans",
    "55-64 years old": "55-64 ans",
    "65 years or older": "65 ans et plus",
    "Prefer not to say": "Non précisé"
}


def filtrer_tranches_age(df: pd.DataFrame, tranches: list) -> pd.DataFrame:
    # Garde les répondants des tranches d'âge choisies (libellés français).
    # Entrée : DataFrame du sondage 2026 et liste de tranches ; une liste vide garde tout le monde.
    # Sortie : nouveau DataFrame filtré, l'entrée n'est pas modifiée.
    if not tranches:
        return df

    valeurs_anglaises = [
        anglais for anglais, francais in TRANCHES_AGE.items()
        if francais in tranches
    ]

    return df[df["Age"].isin(valeurs_anglaises)]


# ---------------------------------------------------------------------------
# Comparaisons entre profils, pays et usages (cartes, jauges, cartes de chaleur)
# ---------------------------------------------------------------------------

ORDRE_EXPERIENCE = ["0-4 ans", "5-9 ans", "10-19 ans", "20 ans et plus"]

TRADUCTIONS_ORGSIZE = {
    "Just me - I am a freelancer, sole proprietor, etc.": "Indépendant",
    "Less than 20 employees": "Moins de 20 salariés",
    "20 to 99 employees": "20 à 99 salariés",
    "100 to 499 employees": "100 à 499 salariés",
    "500 to 999 employees": "500 à 999 salariés",
    "1,000 to 4,999 employees": "1 000 à 4 999 salariés",
    "5,000 to 9,999 employees": "5 000 à 9 999 salariés",
    "10,000 or more employees": "10 000 salariés ou plus"
}

# Façons de regrouper les répondants (nom affiché -> groupes dans l'ordre d'affichage)
DIMENSIONS_PROFIL = {
    "Tranche d'âge": [fr for fr in TRANCHES_AGE.values() if fr != "Non précisé"],
    "Expérience de codage": ORDRE_EXPERIENCE,
    "Taille de l'organisation": list(TRADUCTIONS_ORGSIZE.values())
}

OUTILS_AIFREQ = {
    "AIFreq_1": "Assistants de codage IA",
    "AIFreq_2": "Chats IA généralistes",
    "AIFreq_3": "Agents IA / workflows",
    "AIFreq_4": "Outils IA internes"
}

ORDRE_SENTIMENT_FR = [
    TRADUCTIONS_SENTIMENT[k] for k in
    ["Very favorable", "Somewhat favorable", "Neutral", "Somewhat unfavorable", "Very unfavorable"]
]

ORDRE_USAGE_FR = [
    TRADUCTIONS_AIDAILY[k] for k in
    ["<1 hour and not every day", "<1 hour every day", "1-2 hours/day", "2-4 hours/day", "4+ hours/day"]
]

OPINIONS_FAVORABLES_FR = [TRADUCTIONS_SENTIMENT["Very favorable"], TRADUCTIONS_SENTIMENT["Somewhat favorable"]]

# Indicateurs comparables entre pays : nom affiché -> (colonne, fonction de calcul du taux)
INDICATEURS_PAYS = {
    "Adoption de l'IA dans l'organisation": ("AIUse", calculer_taux_adoption_aiuse),
    "Usage de l'IA au moins 1 h par jour": ("AIDaily", calculer_taux_usage_quotidien_ai),
    "Opinion favorable envers l'IA": ("AISentiment", calculer_taux_sentiment_favorable_ai)
}


def preparer_profil(df: pd.DataFrame, dimension: str) -> pd.Series:
    # Range chaque répondant dans un groupe (libellé français) selon la dimension choisie.
    # Entrée : DataFrame du sondage 2026 et nom d'une dimension de DIMENSIONS_PROFIL.
    # Sortie : série de même index que df ; vide (NaN) si le groupe est inconnu.
    if dimension == "Tranche d'âge":
        groupes = df["Age"].map(TRANCHES_AGE)
        return groupes.where(groupes != "Non précisé")

    if dimension == "Expérience de codage":
        annees = pd.to_numeric(df["YearsCode"], errors="coerce")
        groupes = pd.cut(annees, bins=[-1, 4, 9, 19, 200], labels=ORDRE_EXPERIENCE)
        return groupes.astype(object)

    if dimension == "Taille de l'organisation":
        return df["OrgSize"].map(TRADUCTIONS_ORGSIZE)

    raise ValueError(f"Dimension inconnue : {dimension}")


def taux_par_pays(df: pd.DataFrame, indicateur: str, min_repondants: int = 50) -> pd.DataFrame:
    # Calcule un indicateur de l'axe pour chaque pays assez représenté.
    # Entrée : DataFrame, nom d'un indicateur de INDICATEURS_PAYS, effectif minimal par pays.
    # Sortie : tableau Pays, Taux (en %), Répondants, trié du taux le plus haut au plus bas.
    colonne, fonction = INDICATEURS_PAYS[indicateur]
    lignes = []

    for pays, sous_tableau in df.dropna(subset=[colonne]).groupby("Country"):
        n = len(sous_tableau)

        if n < min_repondants:
            continue

        try:
            taux = fonction(sous_tableau)
        except ZeroDivisionError:
            continue

        lignes.append({"Pays": pays, "Taux": taux, "Répondants": n})

    tableau = pd.DataFrame(lignes, columns=["Pays", "Taux", "Répondants"])

    return tableau.sort_values("Taux", ascending=False).reset_index(drop=True)


def usage_intensif_par_groupe(df: pd.DataFrame, dimension: str, min_repondants: int = 30) -> pd.DataFrame:
    # Part des répondants qui utilisent l'IA au moins 1 h par jour, pour chaque groupe d'une dimension.
    # Sortie : tableau Groupe, Taux (en %), Répondants ; les groupes trop petits sont écartés.
    profil = preparer_profil(df, dimension)
    lignes = []

    for groupe in DIMENSIONS_PROFIL[dimension]:
        sous_tableau = df[profil == groupe]
        n = int(sous_tableau["AIDaily"].notna().sum())

        if n < min_repondants:
            continue

        lignes.append({
            "Groupe": groupe,
            "Taux": calculer_taux_usage_quotidien_ai(sous_tableau),
            "Répondants": n
        })

    return pd.DataFrame(lignes, columns=["Groupe", "Taux", "Répondants"])


def frequence_quotidienne_globale(df: pd.DataFrame) -> pd.Series:
    # Part d'utilisateurs quotidiens de chaque type d'outil, parmi ceux qui l'utilisent.
    resultat = {}

    for colonne, outil in OUTILS_AIFREQ.items():
        reponses = df[colonne].dropna()
        resultat[outil] = round(100 * (reponses == "Daily").sum() / len(reponses), 1) if len(reponses) else float("nan")

    return pd.Series(resultat)


def frequence_quotidienne_par_profil(df: pd.DataFrame, dimension: str, min_repondants: int = 30):
    # Part d'utilisateurs quotidiens de chaque type d'outil, pour chaque groupe d'une dimension.
    # Sortie : (taux, effectifs), deux tableaux groupes x outils ; taux vide (NaN) sous l'effectif minimal.
    profil = preparer_profil(df, dimension)
    taux = pd.DataFrame(index=DIMENSIONS_PROFIL[dimension], columns=list(OUTILS_AIFREQ.values()), dtype=float)
    effectifs = pd.DataFrame(0, index=DIMENSIONS_PROFIL[dimension], columns=list(OUTILS_AIFREQ.values()))

    for groupe in DIMENSIONS_PROFIL[dimension]:
        for colonne, outil in OUTILS_AIFREQ.items():
            reponses = df.loc[profil == groupe, colonne].dropna()
            effectifs.loc[groupe, outil] = len(reponses)

            if len(reponses) >= min_repondants:
                taux.loc[groupe, outil] = round(100 * (reponses == "Daily").sum() / len(reponses), 1)

    return taux, effectifs


def croiser_sentiment_usage(df: pd.DataFrame, lire_par: str = "colonne"):
    # Croise l'opinion envers l'IA (lignes) et le temps d'usage quotidien (colonnes).
    # Entrée : DataFrame ; lire_par = "colonne" (part de chaque opinion dans une durée d'usage)
    # ou "ligne" (part de chaque durée d'usage dans une opinion).
    # Sortie : (effectifs, pourcentages), seulement pour les répondants ayant répondu aux deux questions
    # (« Not sure » exclu).
    donnees = df[["AISentiment", "AIDaily"]].dropna()
    donnees = donnees[donnees["AISentiment"] != "Not sure"]

    opinion = donnees["AISentiment"].map(TRADUCTIONS_SENTIMENT)
    usage = donnees["AIDaily"].map(TRADUCTIONS_AIDAILY)

    effectifs = pd.crosstab(opinion, usage).reindex(
        index=ORDRE_SENTIMENT_FR, columns=ORDRE_USAGE_FR, fill_value=0
    )

    if lire_par == "colonne":
        totaux = effectifs.sum(axis=0).replace(0, float("nan"))
        pourcentages = effectifs.div(totaux, axis=1) * 100
    else:
        totaux = effectifs.sum(axis=1).replace(0, float("nan"))
        pourcentages = effectifs.div(totaux, axis=0) * 100

    return effectifs, pourcentages.round(1)


def taux_favorable_par_usage(effectifs: pd.DataFrame) -> pd.Series:
    # Part d'opinions favorables (très + plutôt) pour chaque durée d'usage.
    # Entrée : tableau d'effectifs renvoyé par croiser_sentiment_usage.
    favorables = effectifs.loc[OPINIONS_FAVORABLES_FR].sum()
    totaux = effectifs.sum().replace(0, float("nan"))

    return (100 * favorables / totaux).round(1)
