#Axe 1  Utilisation de l'IA : vues et filtres

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from interface import reponses_2026
from src.axes.axe_1 import (preparer_aiuse, preparer_aidaily,preparer_frequences_ai, preparer_sentiment_ai) 
from src.components import afficher_carte_graphique, afficher_kpi
from src.axes.axe_1 import (calculer_taux_adoption_aiuse,calculer_taux_usage_quotidien_ai,calculer_taux_sentiment_favorable_ai)
from src.population import filtrer_france, decrire, Population, MENTION_VOLONTAIRES
from src.theme import perimetre_france
from src.axes.axe_1 import TRANCHES_AGE, filtrer_tranches_age
from src.axes.axe_1 import (
    DIMENSIONS_PROFIL, INDICATEURS_PAYS, ORDRE_USAGE_FR, OPINIONS_FAVORABLES_FR,
    preparer_profil, taux_par_pays, usage_intensif_par_groupe, frequence_quotidienne_globale,
    frequence_quotidienne_par_profil, croiser_sentiment_usage, taux_favorable_par_usage
)

# set_page_config doit être la toute première commande Streamlit
st.set_page_config(
    page_title="Axe 1 — Utilisation de l'IA",
    layout="wide"
)

# HAUTEURS DES GRAPHES (en pixels) : à baisser si la page dépasse votre écran
HAUT_DONUT = 300
HAUT_ADOPTION = 340
HAUT_FREQ_SENTIMENT = 380



def kpi_compact(titre, valeur, sous_titre, couleur):
    """Indicateur sur trois lignes (titre, valeur, précision) : environ 75 px de haut."""
    st.markdown(
        f'<div style="background:#FFFFFF;border:1px solid #E6DDF6;border-left:5px solid {couleur};border-radius:12px;padding:8px 14px;">'
        f'<div style="font-size:12px;font-weight:600;color:#665487;">{titre}</div>'
        f'<div style="font-size:24px;font-weight:800;color:{couleur};line-height:1.15;">{valeur}</div>'
        f'<div style="font-size:11px;color:#6B5F86;line-height:1.3;">{sous_titre}</div>'
        '</div>',
        unsafe_allow_html=True
    )


def couper(texte):
    """Coupe un libellé en deux lignes pour éviter les étiquettes inclinées."""
    mots = texte.split()
    if len(mots) < 2:
        return texte
    milieu = (len(mots) + 1) // 2
    return " ".join(mots[:milieu]) + "<br>" + " ".join(mots[milieu:])


ECHELLE_VIOLET = ["#E9DDFB", "#C2A5ED", "#9870D8", "#6841B8", "#452483"]


def afficher_large(fig, cle):
    """Affiche un graphique sur toute la largeur, quelle que soit la version de Streamlit (même méthode que l'accueil)."""
    try:
        st.plotly_chart(fig, width="stretch", key=cle)
    except TypeError:
        st.plotly_chart(fig, use_container_width=True, key=cle)


def cartes_retenir(cartes):
    """Petites cartes « à retenir » en bas d'un onglet : liste de (titre, valeur, précision, couleur)."""
    st.markdown("**Ce qu'il faut retenir de ce graphique**")
    colonnes = st.columns(len(cartes))
    for colonne, (titre, valeur, precision, couleur) in zip(colonnes, cartes):
        with colonne:
            kpi_compact(titre, valeur, precision, couleur)


def legende_perso(qui, n):
    """Population sous une figure dont l'effectif n'est pas celui d'une seule colonne."""
    return Population(qui, 2026, int(n)).libelle()


def carte_de_chaleur(valeurs, textes, colonnes, lignes, titre_barre, zmax, hauteur, survol):
    """Carte de chaleur violette : une case par croisement, valeur écrite dans la case."""
    fig = go.Figure(go.Heatmap(
        z=valeurs.values.tolist(),
        x=colonnes,
        y=lignes,
        zmin=0,
        zmax=zmax,
        colorscale=ECHELLE_VIOLET,
        xgap=3,
        ygap=3,
        hoverongaps=False,
        customdata=survol,
        hovertemplate="%{y}<br>%{x}<br>%{customdata}<extra></extra>",
        colorbar=dict(title=titre_barre, thickness=10, len=0.8)
    ))
    for i, ligne in enumerate(lignes):
        for j, colonne in enumerate(colonnes):
            valeur = valeurs.iloc[i, j]
            if pd.isna(valeur):
                continue
            fig.add_annotation(
                x=colonne, y=ligne, text=textes[i][j], showarrow=False,
                font=dict(size=11, color="#FFFFFF" if valeur / zmax > 0.5 else "#30205E")
            )
    fig.update_yaxes(autorange="reversed", tickfont=dict(size=11))
    fig.update_xaxes(side="top", tickfont=dict(size=10))
    fig.update_layout(
        height=hauteur, margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Arial", color="#35205E")
    )
    return fig


st.markdown("""
<style>


[data-testid="stMetricValue"] {
    font-size: 28px !important;
}


[data-testid="stVerticalBlockBorderWrapper"] {
    padding-top: 0px !important;
    padding-bottom: 0px !important;
}


[data-testid="stCaptionContainer"] p {
    font-size: 11px !important;
}

/* Réduction de l'espace entre les éléments */
div[data-testid="stVerticalBlock"] {
    gap: 0.5rem;
}

</style>
""", unsafe_allow_html=True)


# HEADER  AXE 1
st.markdown("""
<style>
.header-axe {
    background: linear-gradient(110deg, #F1EAFF 0%, #E6DCFA 65%, #D7C6F5 100%);
    border-radius: 20px;
    padding: 14px 22px !important;
    margin-bottom: 8px !important;
    border-radius: 16px !important;
}

.header-badge {
    display: inline-block;
    background: #6841B8;
    color: white;
    padding: 4px 10px !important;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
    margin-bottom: 12px;
}

.header-title {
    color: #30205E;
    font-size: 25px !important;
    font-weight: 800;
    margin: 5px 0 !important;
}

.header-subtitle {
    color: #665487;
    font-size: 12px !important;
    margin-bottom: 4px !important;
}

.header-filters {
    display: flex;
    gap: 10px;
    margin-top: 22px;
}

.header-filter {
    background: rgba(255,255,255,0.75);
    border: 1px solid #D8C8F3;
    border-radius: 12px;
    padding: 10px 15px;
    color: #30205E;
    font-size: 13px;
    font-weight: 600;
}

.header-axe {
    padding: 14px 22px !important;
    margin-bottom: 12px !important;
}

.header-badge {
    font-size: 10px !important;
    padding: 4px 9px !important;
    margin-bottom: 6px !important;
}

.header-title {
    font-size: 27px !important;
    line-height: 1.15 !important;
    margin: 4px 0 !important;
}

.header-subtitle {
    font-size: 12px !important;
    margin-top: 4px !important;
}

.header-filters {
    margin-top: 8px !important;
    gap: 6px !important;
}

.header-filter {
    padding: 4px 9px !important;
    font-size: 10px !important;
}
/* Marges générales de la page */
.block-container {
    padding-top: 0.8rem !important;
    padding-bottom: 0.3rem !important;
}

/* Espacement entre les blocs */
div[data-testid="stVerticalBlock"] {
    gap: 0.45rem !important;
}

/* Padding des cartes bordées : KPI et graphiques */
div[data-testid="stVerticalBlockBorderWrapper"] {
    padding: 0.45rem 0.65rem !important;
}

h3 {
    font-size: 16px !important;
    margin-top: 0 !important;
    margin-bottom: 0.3rem !important;
}

/* Réduire les marges des sous-titres */
[data-testid="stCaptionContainer"] {
    margin-bottom: 0 !important;
}

/* ---- Mise en page « une seule page » ---- */
div[data-testid="stAppDeployButton"], div[data-testid="stMainMenu"], div[data-testid="stDecoration"], footer {
    display: none !important;
}
header[data-testid="stHeader"] {
    background: transparent !important;
}
.block-container {
    padding-top: 0.5rem !important;
    padding-bottom: 0.2rem !important;
    max-width: 1500px;
}
div[data-testid="stVerticalBlock"] {
    gap: 0.3rem !important;
}

/* En-tête sur une seule ligne */
.header-axe {
    display: flex !important;
    align-items: center;
    flex-wrap: wrap;
    gap: 2px 14px;
    padding: 8px 20px !important;
    margin-bottom: 2px !important;
}
.header-axe .header-badge,
.header-axe .header-title,
.header-axe .header-subtitle {
    margin: 0 !important;
}
.header-title {
    font-size: 22px !important;
}

/* Indicateurs plus bas : valeur réduite, petite courbe décorative masquée */
[data-testid="stMetricValue"] {
    font-size: 22px !important;
}
div[data-testid="stMarkdownContainer"] svg[viewBox="0 0 320 30"] {
    display: none;
}
h4 {
    font-size: 14px !important;
    padding: 0 !important;
    margin: 0 !important;
}
</style>

<div class="header-axe">
<div class="header-badge">AXE 1 · ANALYSE 2026</div>
<div class="header-title">Axe 1 : Utilisation de l'IA</div>
<div class="header-subtitle">Comment les développeurs intègrent-ils l'IA dans leur travail ?</div>
</div>

""", unsafe_allow_html=True)

# Chargement des données
df = reponses_2026()

# Périmètre : tous pays ou France seulement (même filtre que les autres axes, gardé en session)
france = perimetre_france()

# Second filtre, propre à cet axe : tranche d'âge (aucune sélection = toutes les tranches)
tranches = st.sidebar.multiselect(
    "Tranche d'âge",
    list(TRANCHES_AGE.values()),
    key="a1_tranches_age",
    placeholder="Toutes les tranches"
)

if france:
    df = filtrer_france(df)
df = filtrer_tranches_age(df, tranches)
zone = "France" if france else "tous pays"
if tranches:
    zone += " · " + ", ".join(tranches)
if df.empty:
    st.warning("Aucun répondant pour ce périmètre.")
    st.stop()


def legende_population(colonne):
    """Population sous une figure : qui, quelle année, combien de répondants (mention des volontaires incluse)."""
    return decrire(df, f"Répondants ({zone})", 2026, colonne).libelle()



# Calcul du KPI adoption de l'IA
try:
    taux_adoption = calculer_taux_adoption_aiuse(df)
    # Calcul du KPI utilisation quotidienne de l'IA
    taux_usage_quotidien = calculer_taux_usage_quotidien_ai(df)
    # Calcul du KPI opinion favorable envers l'IA
    taux_sentiment_favorable = calculer_taux_sentiment_favorable_ai(df)
except ZeroDivisionError:
    # Filtres trop restrictifs : aucune réponse exploitable aux questions de l'axe
    st.warning("Pas assez de réponses à ces questions pour ce périmètre : élargissez les filtres.")
    st.stop()

# Affichage du KPI (3 indicateurs : 3 colonnes)
col1, col2, col3 = st.columns(3)

with col1:
    kpi_compact(
        titre="Adoption de l'IA",
        valeur=f"{taux_adoption} %",
        sous_titre="Organisations utilisant l'IA",
        couleur="#6841B8"
    )

with col2:
    kpi_compact(
        titre="Usage quotidien de l'IA",
        valeur=f"{taux_usage_quotidien} %",
        sous_titre="Utilisent l'IA au moins 1 h par jour",
        couleur="#9875E5"
    )
with col3:
    kpi_compact(
        titre="Opinion favorable envers l'IA",
        valeur=f"{taux_sentiment_favorable} %",
        sous_titre="Opinions favorables parmi les opinions exprimées",
        couleur="#F39B38"
    )




# Préparation des données du graphique
donnees = preparer_aiuse(df)


# DISPOSITION — DONUT + ADOPTION COTE A COTE


onglet_adoption, onglet_usage, onglet_outils, onglet_perception = st.tabs(
    ["Adoption", "Temps d'usage", "Outils d'IA", "Perception"]
)


# COLONNE GAUCHE — DONUT + LEGENDE

with onglet_usage:

    st.subheader("Temps d'utilisation quotidienne de l'IA")

    donnees_daily = preparer_aidaily(df)

    couleurs_daily = [
        "#6841B8",
        "#9071D4",
        "#B8A0E8",
        "#F39B38",
        "#F6C77E"
    ]

    fig_daily = px.pie(
        donnees_daily,
        values="Effectif",
        names="Categorie",
        hole=0.72,
        color_discrete_sequence=couleurs_daily
    )

    fig_daily.add_annotation(
        text=(
            f"<b>{taux_usage_quotidien}%</b>"
            "<br><span style='font-size:10px'>"
            "Utilisent l'IA<br>au moins 1 h par jour"
            "</span>"
        ),
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(
            size=18,
            color="#30205E",
            family="Arial"
        )
    )

    fig_daily.update_traces(
        textposition="inside",
        texttemplate="%{percent:.1%}",
        textfont=dict(
            size=10,
            color="white"
        ),
        hole=0.72,
        marker=dict(
            line=dict(
                color="white",
                width=2
            )
        )
    )

    fig_daily.update_layout(
        showlegend=False,
        height=HAUT_DONUT,
        margin=dict(
            l=0,
            r=0,
            t=4,
            b=4
        ),
        paper_bgcolor="rgba(0,0,0,0)"
    )

    # Donut et légende côte à côte
    col_donut, col_legende = st.columns([1.35, 1])

    with col_donut:

        st.plotly_chart(
            fig_daily,
            use_container_width=True
        )

    with col_legende:

        st.markdown("#### Répartition")

        for i, ligne in donnees_daily.iterrows():

            couleur = couleurs_daily[i]

            st.markdown(
                f"""
                <div style="display:flex; align-items:center; gap:8px;
                            margin:4px 0;">
                    <div style="width:10px; height:10px; border-radius:3px;
                                background-color:{couleur}; flex-shrink:0;"></div>
                    <div style="flex:1; font-size:12px;">
                        {ligne['Categorie']}
                    </div>
                    <div style="font-weight:600; color:{couleur}; font-size:12px;">
                        {ligne['Pourcentage']:.1f}%
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.caption(legende_population("AIDaily"))

    with st.expander("Voir les données"):
        st.dataframe(donnees_daily, hide_index=True)

    # JAUGE — usage d'au moins 1 h par jour pour un groupe au choix
    st.subheader("Qui utilise l'IA au moins 1 h par jour ?")
    col_filtres, col_graphique = st.columns([1, 3])

    with col_filtres:
        dimension_jauge = st.selectbox(
            "Comparer selon",
            list(DIMENSIONS_PROFIL.keys()),
            key="a1_jauge_dimension"
        )
        tableau_groupes = usage_intensif_par_groupe(df, dimension_jauge)
        if tableau_groupes.empty:
            groupe_jauge = None
        else:
            groupe_jauge = st.selectbox(
                "Groupe affiché",
                list(tableau_groupes["Groupe"]),
                key=f"a1_jauge_groupe_{dimension_jauge}"
            )

    with col_graphique:
        if groupe_jauge is None:
            st.info("Aucun groupe n'a assez de répondants (30 minimum) avec les filtres actuels : élargissez-les.")
        else:
            ligne = tableau_groupes[tableau_groupes["Groupe"] == groupe_jauge].iloc[0]
            fig_jauge = go.Figure(go.Indicator(
                mode="gauge+number+delta",
                value=float(ligne["Taux"]),
                number=dict(suffix=" %", font=dict(size=40, color="#452483")),
                delta=dict(reference=float(taux_usage_quotidien), suffix=" pts vs ensemble", valueformat=".1f"),
                title=dict(text=f"{groupe_jauge}", font=dict(size=14)),
                gauge=dict(
                    axis=dict(range=[0, 100], ticksuffix=" %"),
                    bar=dict(color="#6841B8"),
                    bgcolor="#F1ECF8",
                    threshold=dict(line=dict(color="#F39B38", width=4), thickness=0.8, value=float(taux_usage_quotidien))
                )
            ))
            fig_jauge.update_layout(
                height=HAUT_DONUT, margin=dict(l=30, r=30, t=60, b=10),
                paper_bgcolor="rgba(0,0,0,0)", font=dict(family="Arial", color="#35205E")
            )
            afficher_large(fig_jauge, "a1_jauge_usage")
            st.caption("Le trait orange marque le taux de l'ensemble des répondants du périmètre choisi.")

    if groupe_jauge is not None:
        st.caption(legende_perso(f"Répondants ({zone}) du groupe « {groupe_jauge} »", ligne["Répondants"]))
        with st.expander("Voir les données"):
            st.dataframe(tableau_groupes, hide_index=True)

        profil_jauge = preparer_profil(df, dimension_jauge)
        reponses_groupe = df.loc[profil_jauge == groupe_jauge, "AIDaily"].dropna()
        part_4h = 100 * (reponses_groupe == "4+ hours/day").sum() / len(reponses_groupe)
        meilleur = tableau_groupes.sort_values("Taux").iloc[-1]
        plus_bas = tableau_groupes.sort_values("Taux").iloc[0]
        ecart = float(ligne["Taux"]) - float(taux_usage_quotidien)
        cartes_retenir([
            ("Écart avec l'ensemble", f"{ecart:+.1f} points", f"{groupe_jauge} : {ligne['Taux']:.1f} % contre {taux_usage_quotidien} %", "#6841B8"),
            ("Usage très intensif", f"{part_4h:.1f} %", f"du groupe « {groupe_jauge} » : 4 h ou plus par jour", "#9875E5"),
            ("Groupe le plus intensif", f"{meilleur['Taux']:.0f} %",
             f"{meilleur['Groupe']} (le plus bas : {plus_bas['Groupe']}, {plus_bas['Taux']:.0f} %)", "#F39B38")
        ])


# COLONNE DROITE — ADOPTION DE L'IA

with onglet_adoption:

    fig = px.bar(
        donnees,
        x="Pourcentage",
        y="Categorie",
        orientation="h",
        text="Pourcentage",
        hover_data={
            "Effectif": True,
            "Pourcentage": ":.2f"
        },
        color_discrete_sequence=["#6841B8"],
    )

    fig.update_traces(
        texttemplate="%{x:.1f}%",
        textposition="outside",
        marker_color="#6841B8",
        textfont=dict(
            color="#30205E",
            size=11
        ),
    )

    fig.update_layout(
        title="Adoption de l'IA dans les organisations",
        xaxis_title="",
        yaxis_title="",
        xaxis_range=[0, 35],

        yaxis=dict(
            categoryorder="total ascending",
            tickfont=dict(
                size=10,
                color="#4B3A72"
            ),
        ),

        xaxis=dict(
            ticksuffix="%",
            dtick=5,
            tickfont=dict(
                size=10,
                color="#81769B"
            ),
            showgrid=True,
            gridcolor="#EAE3F7",
            zeroline=False,
        ),

        showlegend=False,
        height=HAUT_ADOPTION,

        font=dict(
            family="Arial",
            color="#30205E"
        ),

        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",

        margin=dict(
            l=10,
            r=30,
            t=30,
            b=20
        ),
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.caption(legende_population("AIUse"))

    with st.expander("Voir les données"):
        st.dataframe(donnees, hide_index=True)

    # CARTE DU MONDE — indicateur au choix, pays assez représentés
    st.subheader("Où l'IA est-elle la plus présente ?")
    col_filtres, col_graphique = st.columns([1, 3])

    with col_filtres:
        indicateur_carte = st.selectbox(
            "Indicateur à comparer",
            list(INDICATEURS_PAYS.keys()),
            key="a1_carte_indicateur"
        )
        min_carte = st.slider(
            "Répondants minimum par pays",
            min_value=20, max_value=300, value=50, step=10,
            key="a1_carte_min",
            help="Un pays n'apparaît que s'il compte assez de répondants : sinon son pourcentage serait peu fiable."
        )

    tableau_pays = taux_par_pays(df, indicateur_carte, min_carte)

    with col_graphique:
        if len(tableau_pays) < 2:
            st.info("Moins de deux pays n'atteignent ce seuil avec les filtres actuels : "
                    "passez en « tous pays », choisissez moins de tranches d'âge ou baissez le seuil.")
        else:
            fig_carte = px.choropleth(
                tableau_pays,
                locations="Pays",
                locationmode="country names",
                color="Taux",
                hover_name="Pays",
                hover_data={"Pays": False, "Taux": ":.1f", "Répondants": True},
                color_continuous_scale=ECHELLE_VIOLET,
                projection="natural earth"
            )
            fig_carte.update_layout(
                height=HAUT_ADOPTION + 40,
                margin=dict(l=0, r=0, t=0, b=0),
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Arial", color="#35205E"),
                coloraxis_colorbar=dict(title="%", thickness=10, len=0.7)
            )
            fig_carte.update_geos(
                showframe=False, bgcolor="rgba(0,0,0,0)",
                lataxis_range=[-58, 84],
                showcountries=True, countrycolor="#FFFFFF",
                showland=True, landcolor="#F1ECF8",
                showocean=True, oceancolor="#FFFFFF",
                showcoastlines=True, coastlinecolor="#FFFFFF"
            )
            afficher_large(fig_carte, "a1_carte_pays")

    if len(tableau_pays) >= 2:
        st.caption(legende_perso(
            f"Répondants ({zone}) des {len(tableau_pays)} pays d'au moins {min_carte} répondants",
            tableau_pays["Répondants"].sum()
        ))
        with st.expander("Voir les données"):
            st.dataframe(tableau_pays, hide_index=True)

        premier = tableau_pays.iloc[0]
        dernier = tableau_pays.iloc[-1]
        cartes_retenir([
            ("Pays en tête", f"{premier['Taux']:.0f} %", f"{premier['Pays']} ({premier['Répondants']} répondants)", "#6841B8"),
            ("Pays le plus bas", f"{dernier['Taux']:.0f} %", f"{dernier['Pays']} ({dernier['Répondants']} répondants)", "#9875E5"),
            ("Écart entre les deux", f"{premier['Taux'] - dernier['Taux']:.0f} points",
             f"Médiane des {len(tableau_pays)} pays : {tableau_pays['Taux'].median():.0f} %", "#F39B38")
        ])


# SECTION  FREQUENCE D'UTILISATION ET SENTIMENT IA


# GRAPHIQUE 1  FREQUENCE D'UTILISATION DES OUTILS IA

with onglet_outils:

    donnees_freq = preparer_frequences_ai(df)

    fig_freq = px.bar(
        donnees_freq,
        x="Outil",
        y="Pourcentage",
        color="Categorie",
        barmode="group",
        text="Pourcentage",
        hover_data={
            "Effectif": True,
            "Pourcentage": ":.2f",
            "Categorie": True
        },
        color_discrete_map={
            "Quotidien": "#6841B8",
            "Hebdomadaire": "#A58AE0",
            "Mensuel ou occasionnel": "#E5D9F5"
        }
    )

    fig_freq.update_layout(
    title="Fréquence d'utilisation selon les outils",
    xaxis_title="",
    yaxis_title="Pourcentage",
    xaxis=dict(
        categoryorder="array",
        categoryarray=[
            "Outils IA internes",
            "Agents IA / workflows",
            "Chats IA généralistes",
            "Assistants de codage IA"
        ]
    ),
    yaxis=dict(
        ticksuffix="%",
        dtick=20,
        range=[0, 100],
        showgrid=True,
        gridcolor="#EAE3F7",
        zeroline=False
    ),
    legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="right", x=1,
                font=dict(size=10), title_text=""),
    height=HAUT_FREQ_SENTIMENT,
    margin=dict(l=10, r=10, t=44, b=25),
    font=dict(family="Arial", color="#30205E"),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)"
)

    ordre_outils = [
        "Outils IA internes",
        "Agents IA / workflows",
        "Chats IA généralistes",
        "Assistants de codage IA"
    ]
    fig_freq.update_traces(
        texttemplate="%{y:.0f}%",
        textposition="outside",
        textangle=0,
        textfont=dict(size=10),
        cliponaxis=False
    )
    fig_freq.update_xaxes(
        tickmode="array",
        tickvals=ordre_outils,
        ticktext=[couper(o) for o in ordre_outils],
        tickangle=0,
        tickfont=dict(size=10)
    )

    st.plotly_chart(
        fig_freq,
        use_container_width=True
    )

    n_outils = [int(df[c].notna().sum()) for c in ("AIFreq_1", "AIFreq_2", "AIFreq_3", "AIFreq_4")]
    st.caption(
        f"Population : Répondants ({zone}) · Enquête 2026 · "
        f"{min(n_outils)} à {max(n_outils)} répondants selon l'outil. {MENTION_VOLONTAIRES}"
    )

    with st.expander("Voir les données"):
        st.dataframe(donnees_freq, hide_index=True)

    # CARTE DE CHALEUR — part d'utilisateurs quotidiens par type d'outil et par profil
    st.subheader("Qui utilise quels outils chaque jour ?")
    col_filtres, col_graphique = st.columns([1, 3])

    with col_filtres:
        dimension_outils = st.selectbox(
            "Regrouper les répondants par",
            list(DIMENSIONS_PROFIL.keys()),
            key="a1_heat_outils_dimension"
        )
        st.caption("Une case reste vide quand moins de 30 personnes ont répondu pour ce croisement.")

    taux_outils, effectifs_outils = frequence_quotidienne_par_profil(df, dimension_outils)

    with col_graphique:
        if taux_outils.isna().all().all():
            st.info("Aucune case n'atteint 30 répondants avec les filtres actuels : élargissez-les.")
        else:
            textes = [[("" if pd.isna(v) else f"{v:.0f} %") for v in ligne] for ligne in taux_outils.values]
            survol = [[f"{int(n)} répondants" for n in ligne] for ligne in effectifs_outils.values]
            fig_chaleur = carte_de_chaleur(
                taux_outils, textes, list(taux_outils.columns), list(taux_outils.index),
                "% quotidien", 100, HAUT_FREQ_SENTIMENT - 40, survol
            )
            afficher_large(fig_chaleur, "a1_chaleur_outils")

    if not taux_outils.isna().all().all():
        st.caption(
            f"Population : Utilisateurs de chaque type d'outil ({zone}), groupés par {dimension_outils.lower()} · "
            f"Enquête 2026 · jusqu'à {int(effectifs_outils.values.max())} répondants par case. {MENTION_VOLONTAIRES}"
        )
        with st.expander("Voir les données"):
            st.dataframe(taux_outils.round(1).reset_index().rename(columns={"index": "Groupe"}), hide_index=True)

        globale = frequence_quotidienne_globale(df).dropna()
        empilee = taux_outils.stack()
        outil_haut, outil_bas = globale.idxmax(), globale.idxmin()
        groupe_max, outil_max = empilee.idxmax()
        cartes_retenir([
            ("Outil le plus quotidien", f"{globale.max():.0f} %", f"{outil_haut} : part d'utilisateurs quotidiens", "#6841B8"),
            ("Outil le moins quotidien", f"{globale.min():.0f} %", f"{outil_bas}", "#9875E5"),
            ("Case la plus assidue", f"{empilee.max():.0f} %", f"{groupe_max} · {outil_max}", "#F39B38")
        ])


# GRAPHIQUE 2  SENTIMENT ENVERS L'IA

with onglet_perception:

    donnees_sentiment = preparer_sentiment_ai(df)

    couleurs_sentiment = {
        "Très favorable": "#6841B8",
        "Plutôt favorable": "#9272D2",
        "Neutre": "#C1AFE8",
        "Plutôt défavorable": "#F3A348",
        "Très défavorable": "#E47B55",
        "Ne sait pas": "#D9D5E2"
    }

    fig_sentiment = px.bar(
        donnees_sentiment,
        x="Categorie",
        y="Pourcentage",
        text="Pourcentage",
        color="Categorie",
        color_discrete_map=couleurs_sentiment,
        hover_data={
            "Effectif": True,
            "Pourcentage": ":.2f",
            "Categorie": True
        }
    )

    fig_sentiment.update_traces(
        texttemplate="%{y:.1f}%",
        textposition="outside",
        textfont=dict(size=11)
    )

    fig_sentiment.update_layout(
    title="Attitude des développeurs face à l'IA",
    xaxis_title="",
    yaxis_title="Pourcentage",

    xaxis=dict(
        categoryorder="array",
        categoryarray=[
            "Ne sait pas",
            "Très défavorable",
            "Plutôt défavorable",
            "Neutre",
            "Plutôt favorable",
            "Très favorable"
        ],
        showgrid=True,
        gridcolor="#EAE3F7",
        zeroline=False
    ),

    yaxis=dict(
        ticksuffix="%",
        dtick=10,
        range=[0, 40],
        showgrid=True,
        gridcolor="#EAE3F7",
        zeroline=False
    ),

    showlegend=False,
    height=HAUT_FREQ_SENTIMENT,
    margin=dict(l=10, r=20, t=30, b=25),
    font=dict(family="Arial", color="#30205E"),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)"
)

    ordre_sentiment = [
        "Ne sait pas",
        "Très défavorable",
        "Plutôt défavorable",
        "Neutre",
        "Plutôt favorable",
        "Très favorable"
    ]
    fig_sentiment.update_xaxes(
        tickmode="array",
        tickvals=ordre_sentiment,
        ticktext=[couper(o) for o in ordre_sentiment],
        tickangle=0,
        tickfont=dict(size=10)
    )

    st.plotly_chart(
        fig_sentiment,
        use_container_width=True
    )

    st.caption(legende_population("AISentiment"))

    with st.expander("Voir les données"):
        st.dataframe(donnees_sentiment, hide_index=True)

    # CARTE DE CHALEUR — opinion envers l'IA selon le temps d'usage quotidien
    st.subheader("L'opinion change-t-elle avec le temps d'usage ?")
    col_filtres, col_graphique = st.columns([1, 3])

    with col_filtres:
        lecture = st.radio(
            "Lire le tableau en",
            ["% par durée d'usage", "% par opinion", "Nombre de répondants"],
            key="a1_heat_lecture",
            help="« % par durée d'usage » : chaque colonne fait 100 %. « % par opinion » : chaque ligne fait 100 %."
        )

    effectifs_croises, pourcentages_colonne = croiser_sentiment_usage(df, "colonne")
    _, pourcentages_ligne = croiser_sentiment_usage(df, "ligne")
    total_croise = int(effectifs_croises.values.sum())

    with col_graphique:
        if total_croise == 0:
            st.info("Personne n'a répondu aux deux questions avec les filtres actuels : élargissez-les.")
        else:
            if lecture == "% par durée d'usage":
                valeurs, zmax = pourcentages_colonne, 100
            elif lecture == "% par opinion":
                valeurs, zmax = pourcentages_ligne, 100
            else:
                valeurs, zmax = effectifs_croises.astype(float), max(float(effectifs_croises.values.max()), 1.0)
            suffixe = "" if lecture == "Nombre de répondants" else " %"
            textes = [[("" if pd.isna(v) else f"{v:.0f}{suffixe}") for v in ligne] for ligne in valeurs.values]
            survol = [[f"{int(n)} répondants" for n in ligne] for ligne in effectifs_croises.values]
            fig_croise = carte_de_chaleur(
                valeurs, textes, list(valeurs.columns), list(valeurs.index),
                "Répondants" if suffixe == "" else "%", zmax, HAUT_FREQ_SENTIMENT - 20, survol
            )
            afficher_large(fig_croise, "a1_chaleur_opinion")

    if total_croise > 0:
        st.caption(legende_perso(
            f"Répondants ({zone}) ayant donné une opinion et un temps d'usage (« Ne sait pas » exclu)", total_croise
        ))
        with st.expander("Voir les données"):
            st.dataframe(effectifs_croises.reset_index().rename(columns={"AISentiment": "Opinion"}), hide_index=True)

        favorable = taux_favorable_par_usage(effectifs_croises)
        intensifs = favorable.get("4 heures ou plus par jour")
        legers = favorable.get("Moins d'1 heure, pas tous les jours")
        n_intensifs = int(effectifs_croises["4 heures ou plus par jour"].sum())
        n_legers = int(effectifs_croises["Moins d'1 heure, pas tous les jours"].sum())
        favorable_global = 100 * effectifs_croises.loc[OPINIONS_FAVORABLES_FR].values.sum() / total_croise
        cartes_retenir([
            ("Favorables : 4 h ou plus par jour", "n.d." if pd.isna(intensifs) else f"{intensifs:.0f} %", f"{n_intensifs} répondants", "#6841B8"),
            ("Favorables : moins d'1 h, pas tous les jours", "n.d." if pd.isna(legers) else f"{legers:.0f} %", f"{n_legers} répondants", "#9875E5"),
            ("Favorables : ensemble", f"{favorable_global:.0f} %", f"sur {total_croise} répondants", "#F39B38")
        ])


