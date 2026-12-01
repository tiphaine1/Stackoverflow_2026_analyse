# Architecture de l'axe 2 — Outils d'IA

Question de l'axe : **quels outils d'IA les développeurs utilisent-ils vraiment, à quelle fréquence, lesquels les fidélisent, et en quoi la France se distingue-t-elle du reste du monde ?**
Ce document complète `ARCHITECTURE.md` pour l'axe 2.

## Questions de l'enquête 2026 utilisées

| Colonne(s) | Question (résumé) | Type | Rôle dans l'axe |
| --- | --- | --- | --- |
| `AIFreq_1` à `AIFreq_4` | Fréquence d'usage de 4 types d'outils : assistants / agents de code, chatbots généralistes, agents et workflows, outils internes | un choix par type (`Daily`, `Weekly`, `Monthly or Infrequent`) | fréquence d'usage |
| `AICodeAgentHaveWorkedWith` | Assistants de code utilisés l'an passé | choix multiples (`;`) | outils les plus cités |
| `AICodeAgentAdmired` | Assistants de code utilisés l'an passé et que l'on veut continuer à utiliser | choix multiples (`;`) | fidélité |
| `LLMHaveWorkedWith` | Fournisseurs de modèles de langage utilisés | choix multiples (`;`) | modèles, comparaison France / monde |
| `AIToolCount` | Nombre d'outils d'IA utilisés par semaine | saisie libre numérique | équipement |
| `AIToolSwitch` | A-t-on changé d'outil dans l'année, et pourquoi ? | « No » ou phrase libre | changements d'outil |
| `Role`, `YearsCode`, `Country` | Profil | | croisements et périmètre France |

## Fonctionnalités et fichiers

Page : `pages/2_Outils_d’IA.py` (affichage). Logique : `src/axes/axe_2.py` (pandas, sans Streamlit). Style commun : `ui_style.py`.

| Onglet | Fonctionnalité | Logique : `src/axes/axe_2.py` | Figure |
| --- | --- | --- | --- |
| (en haut) | 4 cartes KPI : usage quotidien des assistants de code, outil n°1, médiane d'outils, part ayant changé d'outil | `part_quotidienne`, `parts_multichoix`, `distribution_nb_outils`, `changement_outil` | `kpi` |
| Usages | Fréquence d'usage par type d'outil | `frequence_par_type` | barres empilées horizontales |
| Assistants de code | Assistants de code les plus cités | `parts_multichoix` | barres horizontales |
| Assistants de code | Fidélité : part des utilisateurs qui veulent continuer | `fidelite`, `ic95` | barres avec intervalle de confiance |
| Assistants de code | Très utilisé, mais apprécié ? | `fidelite` | nuage de bulles (usage × fidélité) |
| Assistants de code | Outils selon le rôle | `outils_par_role`, `famille_role` | carte de chaleur |
| Assistants de code | Usage quotidien selon l'expérience | `quotidien_par_experience`, `tranche_experience` | courbe avec IC 95 % |
| Modèles & France | Fournisseurs de modèles les plus cités | `parts_multichoix` | barres horizontales |
| Modèles & France | La France se distingue-t-elle ? (modèles et assistants de code) | `comparer_zones`, `ecarts_etablis` | points avec IC 95 %, barres groupées |
| Équipement & changements | Nombre d'outils utilisés par semaine | `nettoyer_nb_outils`, `distribution_nb_outils` | barres verticales |
| Équipement & changements | Changement d'outil et raisons | `recoder_changement`, `changement_outil` | barres horizontales |
| À retenir | 5 constats et message pour le commanditaire | résultats ci-dessus | texte et encadré |
| (en bas) | Méthode, population et limites | | expander |

Chaque graphique a un expander « Voir les données » avec le tableau sous-jacent.

## Circulation des données

```
data/survey_results_public_2026.csv        (téléchargé au premier lancement depuis Hugging Face, jamais versionné)
  -> src/data.py : load_survey_data()      (télécharge le fichier s'il est absent, puis le lit)
  -> pages/2_Outils_d’IA.py : charger()    (@st.cache_data : lu une seule fois)
  -> src/population.py : filtrer_france()  (si « France seulement » est activé)
  -> src/axes/axe_2.py                     (parts, fidélité, IC 95 %, comparaisons : DataFrames pandas)
  -> pages/2_Outils_d’IA.py                (figures Plotly, population sous chaque figure)
```

## Mise en page

Un en-tête (`hero`), 4 cartes KPI, puis 5 onglets : Usages · Assistants de code · Modèles & France · Équipement & changements · À retenir. Un expander « Méthode, population et limites » ferme la page. Les graphiques passent par `mise_en_page()` (fond, marges, hauteur) et `barres_h()` (barres horizontales communes).

## Cache et session

- **Cache** (`@st.cache_data`) : le chargement du CSV (`charger`). Les calculs de l'axe sont rapides et ne sont pas mis en cache.
- **Session** (`st.session_state`) : `a2_france`, l'interrupteur « France seulement » de la barre latérale (propre à cet axe). Les graphiques ont des clés `a2_*` (`a2_freq`, `a2_code`, `a2_fid`, `a2_scatter`, `a2_role`, `a2_exp`, `a2_llm`, `a2_llm_fr`, `a2_code_fr`, `a2_nb`, `a2_switch`).
- La comparaison France / monde ignore l'interrupteur : elle utilise toujours les deux populations complètes (`df_fr` et `df_rdm`).

## Choix de méthode

- **Base de chaque pourcentage** : les répondants ayant répondu à la question concernée, jamais l'ensemble du fichier (seuls 35 à 40 % des répondants ont répondu aux questions d'outils). Le n est affiché sous chaque graphique.
- **Choix multiples** : découpés sur `;` (`eclater`). Une personne compte pour chaque outil cité, donc les totaux dépassent 100 %. Les réponses « Other » sont exclues.
- **Fidélité** : « Admired » de l'enquête = utilisé l'an passé ET veut continuer. Fidélité = admirés ÷ utilisateurs, pour les outils d'au moins 30 utilisateurs. On ne compare pas « utilisé » et « veut utiliser » : ces questions n'ont pas la même base.
- **Intervalles de confiance** : 95 %, méthode de Wilson (`ic95`), adaptée aux petits effectifs de la France. Un écart France / reste du monde n'est « établi » que si les deux intervalles ne se chevauchent pas (critère prudent).
- **Nombre d'outils** : saisie libre ; on ne garde que les entiers de 0 à 30 (`MAX_OUTILS`). La médiane résume mieux que la moyenne, la distribution étant très asymétrique.
- **Changement d'outil** : `recoder_changement` range les phrases libres en raisons françaises ; « Not applicable » n'est pas compté comme un changement.
- **Rôles et expérience** : les rôles sont regroupés en 5 familles pour avoir des groupes assez grands (choix de l'équipe) ; familles de moins de 30 répondants écartées. Les tranches d'expérience sont les mêmes que celles de l'axe 5.
- **Population** : chaque figure indique qui, l'année (2026) et l'effectif, avec la mention des volontaires (`population.Population.libelle`). Les résultats ne sont pas représentatifs de l'ensemble des développeurs.
- **Pas de comparaison avec 2025** : aucune harmonisation n'est écrite pour ces questions, donc aucune comparaison n'est faite.

## Points de vigilance

- L'axe a son propre interrupteur `a2_france`, distinct du périmètre partagé `perimetre_france` utilisé par les autres axes : activer l'un n'active pas l'autre.
- Les familles de rôles sont un regroupement subjectif : un rôle non reconnu tombe dans « Autres rôles ».
- Les écarts France / monde sont des associations, pas des causes ; avec environ 420 répondants français, les intervalles sont larges.

## Tests

`tests/test_axe_2.py` (13 fonctions de test, plusieurs paramétrées, données fictives avec les libellés réels de 2026) : découpage des choix multiples, parts et exclusion de « Other », fréquences (somme à 100 % par type), fidélité, nettoyage et distribution du nombre d'outils, recodage du changement d'outil, intervalle de Wilson, écart établi, familles de rôles, outils par rôle, usage quotidien par expérience.

## Exploration

`notebooks/exploration_axe_2.ipynb` : colonnes disponibles et bases, libellés réels, piège des choix multiples, saisie libre du nombre d'outils, contrôle du recodage du changement d'outil, définition de « Admired », effectifs en France et seuil de 30 répondants, premiers résultats (dont Mistral AI en France).
