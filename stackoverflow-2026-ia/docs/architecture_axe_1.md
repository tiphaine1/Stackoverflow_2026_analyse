# Architecture de l'axe 1 — Utilisation de l'IA

Question de l'axe : **comment les développeurs intègrent-ils l'IA dans leur travail ?** (combien l'utilisent, à quelle fréquence, et avec quelle opinion)
Ce document complète `ARCHITECTURE.md` pour l'axe 1.

## Questions de l'enquête 2026 utilisées

| Colonne(s) | Question (résumé) | Type | Rôle dans l'axe |
| --- | --- | --- | --- |
| `AIUse` | Place de l'IA dans l'organisation (outils approuvés, usage facultatif, attendu, mesuré, pas d'IA…) | choix unique | adoption de l'IA |
| `AIDaily` | Temps passé chaque jour avec des outils d'IA | choix unique | usage quotidien |
| `AIFreq_1` à `AIFreq_4` | Fréquence d'usage de 4 familles d'outils : assistants de codage, chats généralistes, agents / workflows, outils internes | un choix par outil (Quotidien, Hebdomadaire, Mensuel ou occasionnel) | fréquence par outil |
| `AISentiment` | Opinion générale envers l'IA (de très favorable à très défavorable) | choix unique | perception |

## Fonctionnalités et fichiers

| Fonctionnalité | Page (affichage) | Logique : `src/axes/axe_1.py` | Fonctions principales |
| --- | --- | --- | --- |
| 3 indicateurs clés (adoption, usage quotidien, opinion favorable) | `pages/1_Utilisation_de_l’IA.py` | `src/axes/axe_1.py` | `calculer_taux_adoption_aiuse`, `calculer_taux_usage_quotidien_ai`, `calculer_taux_sentiment_favorable_ai` |
| Temps d'utilisation quotidienne (anneau et légende) | `pages/1_Utilisation_de_l’IA.py` | `src/axes/axe_1.py` | `preparer_aidaily` |
| Adoption de l'IA dans les organisations (barres horizontales) | `pages/1_Utilisation_de_l’IA.py` | `src/axes/axe_1.py` | `preparer_aiuse` |
| Fréquence d'utilisation selon les outils (barres groupées) | `pages/1_Utilisation_de_l’IA.py` | `src/axes/axe_1.py` | `preparer_frequences_ai` |
| Attitude face à l'IA (barres, de défavorable à favorable) | `pages/1_Utilisation_de_l’IA.py` | `src/axes/axe_1.py` | `preparer_sentiment_ai` |
| Filtre « Tranche d'âge » (barre latérale) | `pages/1_Utilisation_de_l’IA.py` | `src/axes/axe_1.py` | `filtrer_tranches_age`, `TRANCHES_AGE` |
| Carte du monde (onglet Adoption) : indicateur et effectif minimal au choix | `pages/1_Utilisation_de_l’IA.py` | `src/axes/axe_1.py` | `taux_par_pays`, `INDICATEURS_PAYS` |
| Jauge (onglet Temps d'usage) : usage d'au moins 1 h par jour pour un groupe au choix | `pages/1_Utilisation_de_l’IA.py` | `src/axes/axe_1.py` | `usage_intensif_par_groupe`, `preparer_profil`, `DIMENSIONS_PROFIL` |
| Carte de chaleur outils × profils (onglet Outils d'IA) | `pages/1_Utilisation_de_l’IA.py` | `src/axes/axe_1.py` | `frequence_quotidienne_par_profil`, `frequence_quotidienne_globale` |
| Carte de chaleur opinion × temps d'usage (onglet Perception) | `pages/1_Utilisation_de_l’IA.py` | `src/axes/axe_1.py` | `croiser_sentiment_usage`, `taux_favorable_par_usage` |
| Voir les données sous chaque graphique | `pages/1_Utilisation_de_l’IA.py` | résultats des fonctions `preparer_*` | `st.expander`, `st.dataframe` |
| Comptage, effectifs et pourcentages d'une colonne | | `src/harmonisation.py` | `preparer_donnees_categorielle` |

Les quatre fonctions `preparer_*` renvoient un tableau pandas `Categorie`, `Effectif`, `Pourcentage` (et `Outil` pour les fréquences), avec les libellés déjà traduits en français (dictionnaires `TRADUCTIONS_AIUSE`, `TRADUCTIONS_AIDAILY`, `TRADUCTIONS_AIFREQ`, `TRADUCTIONS_SENTIMENT`). La page ne fait que mettre en forme.

## Circulation des données

```
data/survey_results_public_2026.csv        (téléchargé au premier lancement depuis Hugging Face, jamais versionné)
  -> src/data.py : load_survey_data()      (télécharge le fichier s'il est absent, puis le lit)
  -> interface.py : reponses_2026()        (@st.cache_data : lu une seule fois)
  -> pages/1_Utilisation_de_l’IA.py        (df = reponses_2026())
  -> src/axes/axe_1.py                     (taux et tableaux pandas, sans Streamlit)
       -> src/harmonisation.py             (nettoyage, effectifs, pourcentages)
  -> pages/1_Utilisation_de_l’IA.py        (figures Plotly, légende, base sous la plupart des figures)
```

## Mise en page

Une seule page : un en-tête, trois indicateurs, puis quatre onglets. Chaque onglet tient sur un écran.

1. un en-tête sur une ligne (le bouton « France seulement » et le filtre « Tranche d'âge » sont dans la barre latérale) ;
2. trois indicateurs compacts (`kpi_compact`) ;
3. quatre onglets : « Adoption » (barres + carte du monde), « Temps d'usage » (anneau + jauge), « Outils d'IA » (barres groupées + carte de chaleur) et « Perception » (barres + carte de chaleur) ;
4. sous chaque graphique : la légende de population, puis un volet « Voir les données » qui affiche le tableau pandas du graphique ;
5. dans chaque onglet, le second graphique a ses filtres à sa gauche (colonne étroite) et, en bas d'onglet, trois petites cartes « Ce qu'il faut retenir de ce graphique » (`cartes_retenir`, même style que les indicateurs). Leurs valeurs sont calculées à partir des données affichées : elles changent avec les filtres.

Pas d'onglet « À retenir » séparé.

Les hauteurs des graphiques sont des constantes en haut de la page (`HAUT_DONUT`, `HAUT_ADOPTION`, `HAUT_FREQ_SENTIMENT`) : chaque onglet ne montre qu'un graphique, elles sont donc plus grandes qu'avant. `couper()` coupe les libellés longs en deux lignes pour éviter les étiquettes inclinées.

## Graphiques ajoutés et leurs filtres

| Onglet | Graphique | Filtres à côté du graphique (clés de session) | Cartes à retenir |
| --- | --- | --- | --- |
| Adoption | carte du monde du taux par pays | indicateur (`a1_carte_indicateur`), répondants minimum par pays (`a1_carte_min`, 20 à 300) | pays en tête, pays le plus bas, écart et médiane |
| Temps d'usage | jauge du taux d'usage ≥ 1 h par jour, repère orange = ensemble | comparer selon (`a1_jauge_dimension`), groupe (`a1_jauge_groupe_<dimension>`) | écart avec l'ensemble, part de 4 h ou plus, groupe le plus intensif |
| Outils d'IA | carte de chaleur : part d'utilisateurs quotidiens par outil et par groupe | regrouper par (`a1_heat_outils_dimension`) | outil le plus et le moins quotidien, case la plus assidue |
| Perception | carte de chaleur opinion × temps d'usage | lecture en % par durée, % par opinion ou effectifs (`a1_heat_lecture`) | part de favorables chez les 4 h ou plus, chez les usages légers, et dans l'ensemble |

Ces filtres s'ajoutent à « France seulement » et « Tranche d'âge » : tout est recalculé à partir du tableau déjà filtré. Les groupes (`DIMENSIONS_PROFIL`) sont la tranche d'âge (sans « Non précisé »), l'expérience de codage (`YearsCode` regroupé en 0-4, 5-9, 10-19, 20 ans et plus, comme les axes 2, 4 et 5) et la taille de l'organisation (sans « I don't know »).

## Cache et session

- **Cache** (`@st.cache_data`) : le chargement du CSV (`load_survey_data` et `reponses_2026`). Le fichier de 120 Mo n'est lu qu'une fois par session serveur. Les calculs de l'axe sont rapides et ne sont pas mis en cache.
- **Session** (`st.session_state`) : `perimetre_france`, le périmètre « France seulement » (bouton de la barre latérale, fonction commune `perimetre_france` de `src/theme.py`), partagé avec les axes 2 à 5. Sans le bouton, toutes les figures portent sur l'ensemble des répondants.
- **Filtre propre à l'axe** : `a1_tranches_age`, les tranches d'âge choisies dans la barre latérale (aucune sélection = toutes les tranches). Il s'applique après le filtre France et avant tout calcul (`filtrer_tranches_age`) : indicateurs, graphiques, tableaux et légendes suivent. La légende de population cite la tranche choisie.

## Choix de méthode

- **Nettoyage** (`harmonisation.nettoyer_donnees`) : les valeurs manquantes et les cellules vides sont retirées, les espaces autour des réponses sont supprimés. Les pourcentages sont calculés sur les réponses restantes et arrondis à 2 décimales.
- **Adoption de l'IA** : part des réponses `AIUse` qui ne sont ni « My organization does not currently use AI tools or agents for work » ni « Not sure ». Le dénominateur compte toutes les réponses renseignées, « Not sure » comprises : cette réponse est donc comptée comme non adoptante. `AIUse` décrit l'organisation du répondant, pas son usage personnel.
- **Usage quotidien** : part des réponses `AIDaily` égales à « 1-2 hours/day », « 2-4 hours/day » ou « 4+ hours/day » (au moins 1 h par jour). Le dénominateur est le nombre de personnes ayant répondu à cette question.
- **Opinion favorable** : part de « Very favorable » et « Somewhat favorable » parmi les opinions exprimées. Les « Not sure » sont retirés du dénominateur.
- **Fréquence par outil** : un tableau par colonne `AIFreq_k`, concaténés avec une colonne `Outil`. Le pourcentage est calculé à l'intérieur de chaque outil (la somme fait 100 % par outil). Un outil sans répondant n'apparaît pas. La base change donc d'un outil à l'autre.
- **Population** : sous chaque graphique, une légende (`population.decrire(...).libelle()`) indique qui (répondants, zone), l'année (2026) et le nombre de répondants ayant renseigné la question, avec la mention des volontaires : les résultats ne sont pas représentatifs de l'ensemble des développeurs. Pour les fréquences, la base varie d'un outil à l'autre : la légende donne la fourchette.
- **Périmètre** : `filtrer_france` (`src/population.py`) restreint le tableau de réponses avant tout calcul ; les indicateurs, les graphiques et les légendes suivent donc le filtre.
- **Pas de comparaison avec 2025** : aucune harmonisation n'est écrite pour ces questions, donc aucune comparaison n'est faite.

- **Cartes de pays** : un pays n'est affiché que s'il atteint l'effectif minimal choisi (50 par défaut) ; en mode « France seulement » il n'y a qu'un pays, la carte affiche donc un message. Les noms de pays sont ceux de l'enquête, placés avec `locationmode="country names"` de Plotly (un pays non reconnu n'est simplement pas colorié).
- **Seuil de 30 répondants** : jauge et cartes de chaleur écartent les groupes ou cases de moins de 30 réponses (case vide) ; l'effectif de chaque case est dans l'infobulle.
- **Cartes de chaleur opinion × usage** : « Not sure » est exclu ; les pourcentages sont calculés par colonne (durée d'usage) ou par ligne (opinion) selon le choix ; une corrélation n'est pas une cause.

## Points de vigilance

- Les axes de certains graphiques sont fixés à la main (`xaxis_range=[0, 35]` pour l'adoption, `range=[0, 40]` pour l'attitude) : si les données changent, une barre peut dépasser.
- Les fonctions de taux divisent par le nombre de réponses : si les filtres ne laissent aucune réponse (par exemple France et « Non précisé »), elles lèvent `ZeroDivisionError`. La page l'intercepte et affiche un avertissement au lieu d'une erreur. L'accueil fait de même pour les petits pays.

## Tests

`tests/test_axe_1.py` (21 tests, données fictives avec les libellés réels de 2026) : taux d'adoption (valeurs manquantes et « Not sure »), tolérance aux espaces, taux d'usage quotidien, taux d'opinion favorable, traduction et pourcentages de `preparer_aiuse`, `preparer_aidaily` et `preparer_sentiment_ai`, fréquences par outil (un bloc par outil, somme à 100 %, outil absent omis), et vérification que les fonctions ne modifient pas le tableau d'entrée. Deux tests couvrent le filtre par tranche d'âge (sélection de tranches et liste vide) ; dix autres couvrent les groupes de profil, les taux par pays (seuil, tri, résultat vide), la jauge, les fréquences quotidiennes par groupe et le croisement opinion × usage (« Not sure » exclu, données vides).

## Exploration

`notebooks/Axe_1_Exploration_IA.ipynb` : exploration de la colonne `AIUse` (adoption de l'IA) avant l'écriture de la logique.
