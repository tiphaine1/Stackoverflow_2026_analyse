# L'IA chez les développeurs : enquête Stack Overflow 2026

> **L'IA est-elle devenue un outil indispensable aux développeurs, ou suscite-t-elle encore de la méfiance ?**

Application d'analyse interactive (Streamlit) construite à partir de l'enquête annuelle **Stack Overflow Developer Survey 2026**, dans le cadre du projet final du module de data visualisation.

- **Application en ligne :** https://stackoverflow-2026-ia.streamlit.app/
- **Commanditaire :** direction technique d'une organisation qui doit décider comment équiper ses développeurs en outils d'IA
- **Données :** 30 903 répondants issus de 169 pays (enquête 2026)

## Ce que contient l'application

Un tableau de bord principal et cinq axes d'approfondissement, chacun avec ses filtres et ses vues.

| Page | Question traitée |
|---|---|
| **Stack Overflow Developer Survey 2026** (accueil) | Qui répond ? Langages, répartition dans le monde, niveau d'études, secteurs d'activité, avec un filtre par pays. |
| **Utilisation de l'IA** (axe 1) | Comment les développeurs intègrent-ils l'IA dans leur travail : adoption, temps d'usage quotidien, fréquence selon les outils, opinion. |
| **Outils d'IA** (axe 2) | Quels outils les développeurs utilisent-ils vraiment, à quelle fréquence, lesquels les fidélisent, et en quoi la France se distingue-t-elle du reste du monde ? |
| **Confiance dans l'IA** (axe 3) | Les développeurs font-ils confiance à l'IA ? Confiance, opinion et tâches complexes, selon le profil et selon le pays. |
| **Utilité perçue et freins** (axe 4) | À quoi l'IA sert-elle vraiment aux développeurs, et qu'est-ce qui les freine ? |
| **Profil des développeurs** (axe 5) | Qui répond à l'enquête, depuis combien de temps il code, et comment son profil se relie à l'usage de l'IA. |

## Rigueur méthodologique

- **Les répondants sont des volontaires** à une enquête en ligne : les parts affichées sont celles des répondants, jamais celles de l'ensemble des développeurs.
- **Chaque figure indique sa population** : qui, quelle année, combien de répondants (`src/population.py`).
- **Les écarts entre groupes** sont accompagnés d'intervalles de confiance à 95 % (axes 3 et 5), et les groupes trop petits sont écartés.
- **Les mesures d'utilité sont des perceptions déclarées**, pas une mesure de la productivité (axe 4).

## Lancer l'application en local

Il faut Python 3.10 ou plus récent.

```bash
git clone https://github.com/tiphaine1/Stackoverflow_2026_analyse.git
cd Stackoverflow_2026_analyse/stackoverflow-2026-ia

python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements.txt

streamlit run app.py
```

L'application s'ouvre sur http://localhost:8501. Il faut lancer ces commandes depuis le dossier `stackoverflow-2026-ia/`, celui qui contient `app.py`.

**Données.** Elles ne sont jamais versionnées dans le dépôt (dossier `data/` ignoré par Git). Au premier lancement, `src/data.py` télécharge les deux fichiers CSV (environ 120 Mo) depuis un jeu de données public Hugging Face, puis les garde en cache. Pour repartir de la source officielle (archive Stack Overflow sur GitHub) :

```bash
python scripts/download_data.py
```

## Tests

```bash
pytest
```

Les tests couvrent la logique d'analyse des axes (`tests/test_axe_*.py`) et le calcul de la population (`tests/test_population.py`).

## Architecture du projet

Principe : **l'analyse est séparée de l'interface**. Les calculs sont dans `src/` (sans Streamlit) ; les pages ne font qu'afficher.

```
stackoverflow-2026-ia/
├── app.py                  # sommaire de l'application (st.navigation) : nom des pages
├── accueil.py              # tableau de bord principal
├── pages/                  # une page par axe (le nom du fichier donne le nom affiché)
│   ├── 1_Utilisation_de_l’IA.py
│   ├── 2_Outils_d’IA.py
│   ├── 3_Confiance_dans_l’IA.py
│   ├── 4_Utilité_perçue_et_freins.py
│   └── 5_Profil_des_développeurs.py
├── interface.py            # chargement mis en cache et affichage de la population
├── ui_style.py             # habillage visuel commun
├── src/
│   ├── data.py             # téléchargement et chargement des données (cache)
│   ├── population.py       # définition de la population et libellé « qui / année / n »
│   ├── components.py       # composants d'affichage réutilisables
│   ├── theme.py            # couleurs et thème graphique
│   ├── harmonisation.py    # correspondances entre années (optionnel)
│   └── axes/axe_1.py … axe_5.py   # logique d'analyse de chaque axe
├── scripts/                # download_data.py, explorer_schema.py
├── notebooks/              # explorations de chaque axe
├── tests/                  # tests de la logique d'analyse
└── docs/                   # cadrage et architecture détaillée des axes
```

**Circulation des données :** fichiers CSV (`data/`) → `src/data.py` (mise en cache avec `@st.cache_data`) → `src/population.py` (périmètre et effectifs) → `src/axes/axe_N.py` (calculs) → `pages/` (filtres, graphiques) → figure avec sa population. Les choix de l'utilisateur (filtres) sont gardés dans `st.session_state`.

Pour le détail : [ARCHITECTURE.md](stackoverflow-2026-ia/ARCHITECTURE.md), [docs/architecture_axes_3_5.md](stackoverflow-2026-ia/docs/architecture_axes_3_5.md) et [docs/architecture_axe_4.md](stackoverflow-2026-ia/docs/architecture_axe_4.md).

## Équipe

| Partie | Responsable |
|---|---|
| Tableau de bord principal, axe 1 : Utilisation de l'IA | Tiphaine KENMOGNE |
| Axe 2 : Outils d'IA | Badr BOUKH |
| Axes 3 et 5 : Confiance dans l'IA, Profil des développeurs | Ayoub CHABBA |
| Axe 4 : Utilité perçue et freins | Ismail JANBOUBI |

Chaque axe a été développé sur sa propre branche (`axe-1` à `axe-5`) puis fusionné dans `main` : l'historique Git montre qui a fait quoi.

## Déploiement

L'application est hébergée sur Streamlit Community Cloud : dépôt `tiphaine1/Stackoverflow_2026_analyse`, branche `main`, fichier principal `stackoverflow-2026-ia/app.py`. Chaque `git push` sur `main` met l'application à jour. Si elle affiche « Error running app » après une mise en veille, utiliser **Manage app > Reboot app**.

## Source des données

Enquête **Stack Overflow Developer Survey 2026** : https://survey.stackoverflow.co/2026 (archive officielle : dépôt GitHub `StackExchange/Survey`).
