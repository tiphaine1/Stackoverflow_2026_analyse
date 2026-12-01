# Architecture technique (à compléter au fil du projet)

## Fonctionnalités principales
| Fonctionnalité | Fichiers | Fonctions |
|---|---|---|
| Téléchargement des données | scripts/download_data.py | main |
| Chargement | src/data.py | charger_reponses, charger_schema |
| Population et libellé | src/population.py | filtrer_france, decrire, Population.libelle |
| Cache Streamlit | interface.py | reponses_2026, schema_2026 |
| Tableau de bord principal et message pour le commanditaire | accueil.py (app.py : sommaire des pages, `st.navigation`) | `calculer_taux_adoption_aiuse`, `calculer_taux_usage_quotidien_ai`, `calculer_taux_sentiment_favorable_ai` (src/axes/axe_1.py) |
| Axes 1 à 5 | src/axes/axe_N.py (logique), pages/N_Axe_N.py (vues) | |
| Axe 4 : utilité perçue et freins | src/axes/axe_4.py, pages/4_Axe_4.py | détail : docs/architecture_axe_4.md |

## Circulation des données
`data/*.csv` → `src/data.py` → `interface.py` (@st.cache_data) → filtrage `src/population.py` → `src/axes/axe_N.py` → `pages/` → figure + libellé de population.

## Cache et session
- **@st.cache_data** : chargement des CSV (interface.py).
- **st.session_state** : périmètre (France / tous pays), filtres des axes (clés préfixées par axe).

## Séparation analyse / interface
`src/` n'importe jamais Streamlit. Seuls `app.py`, `pages/` et `interface.py` l'utilisent.

## Harmonisation 2025 (optionnel)
Voir `src/harmonisation.py`.

## Documentation détaillée par axe

- Axes 3 (confiance dans l'IA) et 5 (profil des développeurs) : [docs/architecture_axes_3_5.md](docs/architecture_axes_3_5.md), avec les pièges des données dans [docs/connaissances_axes_3_5.md](docs/connaissances_axes_3_5.md).
- Axe 1 (utilisation de l'IA) : [docs/architecture_axe_1.md](docs/architecture_axe_1.md).
- Axe 2 (outils d'IA) : [docs/architecture_axe_2.md](docs/architecture_axe_2.md).
- Axe 4 (utilité perçue et freins) : [docs/architecture_axe_4.md](docs/architecture_axe_4.md).
