"""Point d'entrée de l'application : sommaire des pages.

- Le tableau de bord principal est dans accueil.py.
- Les axes sont dans le dossier pages/ : ils sont détectés automatiquement. Le nom affiché
  dans la barre latérale est le nom du fichier sans le numéro du début, avec des espaces
  à la place des « _ » (exemple : 2_Outils_d'IA.py s'affiche « Outils d'IA »).
- Pour changer un nom affiché, il suffit de renommer le fichier.
"""
from pathlib import Path

import streamlit as st

RACINE = Path(__file__).resolve().parent

pages = [
    st.Page("accueil.py", title="Stack Overflow Developer Survey 2026", default=True),
]

for fichier in sorted((RACINE / "pages").glob("*.py")):
    numero, _, reste = fichier.stem.partition("_")
    titre = (reste if numero.isdigit() else fichier.stem).replace("_", " ")
    pages.append(
        st.Page(
            f"pages/{fichier.name}",
            title=titre,
            url_path=f"axe-{numero}" if numero.isdigit() else None,
        )
    )

st.navigation(pages).run()
