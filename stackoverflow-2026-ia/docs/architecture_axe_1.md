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
| Bloc « À retenir » (3 chiffres et un message) | `pages/1_Utilisation_de_l’IA.py` | résultats ci-dessus | |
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

Une seule page, sans onglet, pensée pour tenir sur un écran :

1. un en-tête sur une ligne ;
2. trois indicateurs compacts (`kpi_compact`) ;
3. à gauche, le temps d'utilisation quotidienne (anneau et légende) ; à droite, l'adoption dans les organisations ;
4. la fréquence d'utilisation par outil et l'attitude face à l'IA, côte à côte ;
5. le bloc « À retenir ».

Les hauteurs des graphiques sont des constantes en haut de la page (`HAUT_DONUT`, `HAUT_ADOPTION`, `HAUT_FREQ_SENTIMENT`) : on les baisse si la page dépasse l'écran. `couper()` coupe les libellés longs en deux lignes pour éviter les étiquettes inclinées.

## Cache et session

- **Cache** (`@st.cache_data`) : le chargement du CSV (`load_survey_data` et `reponses_2026`). Le fichier de 120 Mo n'est lu qu'une fois par session serveur. Les calculs de l'axe sont rapides et ne sont pas mis en cache.
- **Session** (`st.session_state`) : cet axe n'en utilise pas. Il n'a ni filtre ni périmètre France / Monde : toutes les figures portent sur l'ensemble des répondants.

## Choix de méthode

- **Nettoyage** (`harmonisation.nettoyer_donnees`) : les valeurs manquantes et les cellules vides sont retirées, les espaces autour des réponses sont supprimés. Les pourcentages sont calculés sur les réponses restantes et arrondis à 2 décimales.
- **Adoption de l'IA** : part des réponses `AIUse` qui ne sont ni « My organization does not currently use AI tools or agents for work » ni « Not sure ». Le dénominateur compte toutes les réponses renseignées, « Not sure » comprises : cette réponse est donc comptée comme non adoptante. `AIUse` décrit l'organisation du répondant, pas son usage personnel.
- **Usage quotidien** : part des réponses `AIDaily` égales à « 1-2 hours/day », « 2-4 hours/day » ou « 4+ hours/day » (au moins 1 h par jour). Le dénominateur est le nombre de personnes ayant répondu à cette question.
- **Opinion favorable** : part de « Very favorable » et « Somewhat favorable » parmi les opinions exprimées. Les « Not sure » sont retirés du dénominateur.
- **Fréquence par outil** : un tableau par colonne `AIFreq_k`, concaténés avec une colonne `Outil`. Le pourcentage est calculé à l'intérieur de chaque outil (la somme fait 100 % par outil). Un outil sans répondant n'apparaît pas. La base change donc d'un outil à l'autre.
- **Population** : sous la plupart des graphiques, une légende indique la base (nombre de répondants ayant renseigné la question). Les répondants sont des volontaires à une enquête en ligne : les résultats ne sont pas représentatifs de l'ensemble des développeurs.
- **Pas de comparaison avec 2025** : aucune harmonisation n'est écrite pour ces questions, donc aucune comparaison n'est faite.

## Points de vigilance

- Les axes de certains graphiques sont fixés à la main (`xaxis_range=[0, 35]` pour l'adoption, `range=[0, 40]` pour l'attitude) : si les données changent, une barre peut dépasser.
- Le bloc « À retenir » dit « des développeurs utilisent l'IA dans leur environnement professionnel » à partir du taux d'adoption, alors que `AIUse` décrit la politique de l'organisation. La formule est à nuancer à l'oral ou à reformuler.
- La mention complète de la population (`population.Population.libelle`, avec l'année et la mention des volontaires) est utilisée dans d'autres axes. Sur cet axe, seule la base (`n`) est affichée sous certains graphiques (pas sous l'anneau du temps quotidien) ; la mention des volontaires reste à ajouter à chaque figure.

## Tests

`tests/test_axe_1.py` (9 tests, données fictives avec les libellés réels de 2026) : taux d'adoption (valeurs manquantes et « Not sure »), tolérance aux espaces, taux d'usage quotidien, taux d'opinion favorable, traduction et pourcentages de `preparer_aiuse`, `preparer_aidaily` et `preparer_sentiment_ai`, fréquences par outil (un bloc par outil, somme à 100 %, outil absent omis), et vérification que les fonctions ne modifient pas le tableau d'entrée.

## Exploration

`notebooks/Axe_1_Exploration_IA.ipynb` : exploration de la colonne `AIUse` (adoption de l'IA) avant l'écriture de la logique.
