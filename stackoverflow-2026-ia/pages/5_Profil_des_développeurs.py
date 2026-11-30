import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from src import data, population
from src.axes import axe_5
from src.theme import (nombres_fr, pct_fr, points_ic, perimetre_france, appliquer_theme, entete, carte_kpi, style_figure, bloc_retenir,
                       encadre, jauge)

st.set_page_config(page_title="Axe 5 - Profil", layout="wide")
appliquer_theme()
entete("AXE 5 · ANALYSE 2026", "Axe 5 : Profil des développeurs",
       "Qui répond à l'enquête, depuis combien de temps il code, et comment ce profil se relie à l'usage de l'IA ?")

VIOLET, VIOLET_2, VERT, ORANGE = "#6841B8", "#8D6DE0", "#3FAF7F", "#E8925A"

TRAD = {
    "Under 18 years old": "Moins de 18 ans", "18-24 years old": "18-24 ans",
    "25-34 years old": "25-34 ans", "35-44 years old": "35-44 ans",
    "45-54 years old": "45-54 ans", "55-64 years old": "55-64 ans",
    "65 years or older": "65 ans et plus", "Prefer not to say": "Préfère ne pas répondre",
    "Employed": "Salarié", "Independent contractor, freelancer, or self-employed": "Indépendant / freelance",
    "Student": "Étudiant", "Not employed": "Sans emploi", "Retired": "Retraité",
    "I prefer not to say": "Préfère ne pas répondre",
    "Bachelor's degree (B.A., B.S., B.Eng., etc.)": "Licence",
    "Master's degree (M.A., M.S., M.Eng., MBA, etc.)": "Master",
    "Some college/university study without earning a degree": "Études sup. sans diplôme",
    "Secondary school (e.g. American high school, German Realschule or Gymnasium, etc.)": "Lycée / secondaire",
    "Professional degree (JD, MD, Ph.D, Ed.D, etc.)": "Diplôme professionnel / doctorat",
    "Associate degree (A.A., A.S., etc.)": "Bac+2 (associate)",
    "Primary/elementary school": "École primaire", "Other, please specify": "Autre",
    "Developer, full-stack": "Développeur full-stack", "Developer, back-end": "Développeur back-end",
    "Architect, software or solutions": "Architecte logiciel",
    "Developer, desktop or enterprise applications": "Développeur desktop / entreprise",
    "Developer, front-end": "Développeur front-end",
    "Developer, embedded applications or devices": "Développeur embarqué",
    "Academic researcher": "Chercheur académique", "Developer, mobile": "Développeur mobile",
    "Engineering manager": "Manager ingénierie", "Other": "Autre",
    "Just me - I am a freelancer, sole proprietor, etc.": "Moi seul (freelance)",
    "Less than 20 employees": "Moins de 20 salariés", "20 to 99 employees": "20 à 99 salariés",
    "100 to 499 employees": "100 à 499 salariés", "500 to 999 employees": "500 à 999 salariés",
    "1,000 to 4,999 employees": "1 000 à 4 999 salariés", "5,000 to 9,999 employees": "5 000 à 9 999 salariés",
    "10,000 or more employees": "10 000 salariés ou plus",
    "I don't know": "Je ne sais pas", "I don’t know": "Je ne sais pas",
}
ORDRE_TAILLE = [
    "Just me - I am a freelancer, sole proprietor, etc.", "Less than 20 employees",
    "20 to 99 employees", "100 to 499 employees", "500 to 999 employees",
    "1,000 to 4,999 employees", "5,000 to 9,999 employees", "10,000 or more employees",
    "I don't know",
]


def fr(valeur):
    return TRAD.get(str(valeur), str(valeur))


def traduire(table, colonne):
    t = table.copy()
    t[colonne] = t[colonne].map(fr)
    return t


def fmt(n):
    return f"{n:,}".replace(",", " ")


GRIS = "#D9D5E2"
# Couleurs porteuses de sens : dégradé pour ce qui est ordonné, familles de couleurs pour les catégories
COULEURS_AGE = dict(zip(["Moins de 18 ans", "18-24 ans", "25-34 ans", "35-44 ans", "45-54 ans", "55-64 ans",
                         "65 ans et plus"],
                        ["#E6DCFA", "#C9B8F0", "#A88BE6", "#8D6DE0", "#6841B8", "#4B2A99", "#2B1757"]))
COULEURS_STATUT = {"Salarié": "#6841B8", "Indépendant / freelance": "#9875E5", "Étudiant": "#3FAF7F",
                   "Sans emploi": "#F39B38", "Retraité": "#81769B"}
COULEURS_ETUDES = dict(zip(["École primaire", "Lycée / secondaire", "Études sup. sans diplôme", "Bac+2 (associate)",
                            "Licence", "Master", "Diplôme professionnel / doctorat"],
                           ["#E6DCFA", "#C9B8F0", "#A88BE6", "#8D6DE0", "#6841B8", "#4B2A99", "#2B1757"]))
COULEURS_PAR_COLONNE = {"Age": COULEURS_AGE, "Employment": COULEURS_STATUT, "Education": COULEURS_ETUDES}


def barres(table, colonne, n=8, couleurs=None):
    t = table.head(n).iloc[::-1]
    fig = px.bar(t, x="Part (%)", y=colonne, orientation="h", text="Part (%)",
                 color_discrete_sequence=[VIOLET])
    fig.update_traces(texttemplate="%{x:.1f} %", textposition="outside", cliponaxis=False)
    if couleurs:
        fig.update_traces(marker_color=[couleurs.get(v, GRIS) for v in t[colonne]])
    fig.update_layout(template="plotly_white", yaxis_title=None, xaxis_title="% des répondants",
                      height=max(260, 40 * len(t) + 80), margin=dict(l=10, r=40, t=10, b=10))
    return style_figure(fig)


@st.cache_data
def charger():
    return data.load_survey_data()[0]


brut = charger()
df = brut
france = perimetre_france()
if france:
    df = population.filtrer_france(df)
st.sidebar.caption(f"Répondants : {fmt(len(df))}")
zone = "France" if france else "Monde"
st.caption(f"Zone : {zone} · Enquête 2026 · Répondants volontaires : résultats non représentatifs de l'ensemble des développeurs.")

ORDRE_ETUDES = [
    "Primary/elementary school",
    "Secondary school (e.g. American high school, German Realschule or Gymnasium, etc.)",
    "Some college/university study without earning a degree", "Associate degree (A.A., A.S., etc.)",
    "Bachelor's degree (B.A., B.S., B.Eng., etc.)", "Master's degree (M.A., M.S., M.Eng., MBA, etc.)",
    "Professional degree (JD, MD, Ph.D, Ed.D, etc.)", "Other, please specify",
]
ORDRE_GROUPES = {"Tranche": axe_5.ORDRE_EXP, "Age": axe_5.ORDRE_AGE, "OrgSize": ORDRE_TAILLE, "Education": ORDRE_ETUDES}


def legende(sous_df, colonne):
    """Population derrière une figure : qui, quelle année, combien de répondants."""
    base = sous_df[sous_df[colonne].notna()]
    return population.decrire(base, f"Répondants ({zone})", 2026, colonne).libelle()


# ---------- Calculs ----------
df2 = df.assign(Tranche=axe_5.tranche_experience(df))
repond_ia = axe_5.utilise_ia(df2).notna()
part_j, n_age = axe_5.part_jeunes(df)
part_s = axe_5.part_salaries(df)
med = axe_5.annees_pratique_mediane(df)
part_ia, n_ia = axe_5.part_utilisateurs_ia(df)
age_t, _ = axe_5.distribution(df, "Age")
exp_t, n_exp = axe_5.repartition_experience(df)
cr = axe_5.ajouter_ic(axe_5.croisement_ia(df2, "Tranche"))

# ---------- KPI ----------
if len(cr) >= 2 and part_ia == part_ia:
    _lo, _hi = cr["Part utilisateurs IA (%)"].min(), cr["Part utilisateurs IA (%)"].max()
    encadre(f"<b>En une phrase</b> : {part_ia:.0f} % des répondants utilisent au moins un outil d'IA, et cet usage "
            f"varie peu avec l'expérience (de {pct_fr(_lo)} à {pct_fr(_hi)}). Les répondants sont plutôt jeunes "
            f"({part_j:.0f} % ont 18-34 ans) et salariés ({part_s:.0f} %).")
k1, k2, k3 = st.columns(3)
with k1:
    carte_kpi("Répondants", fmt(len(df)), f"Répondants ({zone}) · enquête 2026", VIOLET)
with k2:
    carte_kpi("Utilisateurs d'IA", f"{part_ia:.1f} %" if n_ia else "n.d.",
              f"Utilisent au moins un outil d'IA · base : {fmt(n_ia)} répondants", ORANGE)
with k3:
    carte_kpi("Jeunes développeurs", f"{part_j:.1f} %" if n_age else "n.d.",
              f"Âgés de 18 à 34 ans · base : {fmt(n_age)} répondants", VIOLET_2)
k4, k5, k6 = st.columns(3)
with k4:
    carte_kpi("Salariés", f"{part_s:.1f} %" if part_s == part_s else "n.d.",
              f"Statut « salarié » · base : {fmt(df['Employment'].notna().sum())} répondants", VERT)
with k5:
    carte_kpi("Expérience médiane", f"{med:.0f} ans" if med == med else "n.d.",
              f"Années de pratique du code · base : {fmt(n_exp)} répondants", VIOLET)
with k6:
    carte_kpi("Âge le plus fréquent", fr(age_t.iloc[0]["Age"]) if len(age_t) else "n.d.",
              f"Tranche d'âge la plus représentée · base : {fmt(df['Age'].notna().sum())} répondants", VIOLET_2)

# ---------- Onglets ----------
t1, t2, t3, t4, t5, t6 = st.tabs(["Qui sont-ils ?", "Expérience", "Profils et IA", "France vs Monde",
                                  "Explorer", "À retenir"])

with t1:
    st.markdown(f"#### Des répondants plutôt jeunes et salariés : {part_j:.0f} % ont 18-34 ans, {part_s:.0f} % sont salariés")
    ordre = [o for o in axe_5.ORDRE_AGE if o in age_t["Age"].values]
    age_fr = age_t.set_index("Age").reindex(ordre).reset_index()
    age_fr["Age"] = age_fr["Age"].map(fr)
    fig = px.bar(age_fr, x="Age", y="Part (%)", text="Part (%)", color_discrete_sequence=[VIOLET])
    fig.update_traces(texttemplate="%{y:.1f} %", textposition="outside", cliponaxis=False,
                      marker_color=[COULEURS_AGE.get(a, GRIS) for a in age_fr["Age"]])
    fig.update_layout(template="plotly_white", xaxis_title=None, yaxis_title="% des répondants", height=340)
    st.plotly_chart(style_figure(fig), width="stretch")
    st.caption(legende(df, "Age"))
    c1, c2 = st.columns(2)
    for col, colonne, titre in ((c1, "Employment", "Statut professionnel"), (c2, "Education", "Niveau d'études")):
        table, n = axe_5.distribution(df, colonne)
        if colonne == "Education":  # échelle ordonnée : du primaire au doctorat, « Autre » à la fin
            table = table.set_index(colonne).reindex([e for e in ORDRE_ETUDES if e in table[colonne].values]).reset_index()
            titre = "Niveau d'études (du primaire au doctorat)"
        col.markdown(f"**{titre}**")
        col.plotly_chart(barres(traduire(table, colonne), colonne, couleurs=COULEURS_PAR_COLONNE[colonne]),
                         width="stretch")
        col.caption(legende(df, colonne))
    c3, c4 = st.columns(2)
    table, n = axe_5.distribution(df, "Role")
    c3.markdown("**Rôle principal** (10 plus fréquents)")
    c3.plotly_chart(barres(traduire(table, "Role"), "Role", n=10), width="stretch")
    c3.caption(legende(df, "Role"))
    table, n = axe_5.distribution(df, "OrgSize")
    table = traduire(table, "OrgSize")
    ordre_fr = list(dict.fromkeys(fr(o) for o in ORDRE_TAILLE))
    table = table[table["OrgSize"].isin(ordre_fr)].copy()
    table["rang"] = table["OrgSize"].map(ordre_fr.index)
    table = table.sort_values("rang")
    c4.markdown("**Taille de l'entreprise (du plus petit au plus grand)**")
    fig = px.scatter(table, x="Part (%)", y="OrgSize", text=table["Part (%)"].map(pct_fr))
    for _, ligne in table.iterrows():
        fig.add_shape(type="line", x0=0, x1=ligne["Part (%)"], y0=ligne["OrgSize"], y1=ligne["OrgSize"],
                      line=dict(color="#C9B8F0", width=3), layer="below")
    fig.update_traces(marker=dict(size=15, color=[GRIS if g == "Je ne sais pas" else ORANGE for g in table["OrgSize"]],
                                  line=dict(color="white", width=2)),
                      textposition="middle right", textfont=dict(size=11, color="#30205E"), cliponaxis=False)
    fig.update_yaxes(categoryorder="array", categoryarray=list(table["OrgSize"])[::-1], title="")
    fig.update_xaxes(title="% des répondants", ticksuffix=" %", range=[0, table["Part (%)"].max() * 1.25])
    fig.update_layout(height=420, margin=dict(l=10, r=30, t=10, b=10))
    c4.plotly_chart(style_figure(fig), width="stretch")
    c4.caption(legende(df, "OrgSize"))

with t2:
    st.markdown(f"#### La moitié des répondants codent depuis au moins {med:.0f} ans" if med == med
                else "#### Expérience en programmation")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Tranches d'expérience en programmation**")
        st.plotly_chart(barres(exp_t, "Tranche", n=4, couleurs=dict(zip(axe_5.ORDRE_EXP, ["#C9B8F0", "#9875E5", "#6841B8", "#2B1757"]))), width="stretch")
        st.caption(legende(df2, "Tranche"))
    with c2:
        st.markdown("**Distribution détaillée**")
        histo = pd.DataFrame({"Années": pd.to_numeric(df2["YearsCode"], errors="coerce").clip(upper=50),
                              "Tranche": df2["Tranche"]}).dropna()
        fig = px.histogram(histo, x="Années", color="Tranche", nbins=51, range_x=[-0.5, 50.5],
                           color_discrete_map=dict(zip(axe_5.ORDRE_EXP, ["#C9B8F0", "#9875E5", "#6841B8", "#2B1757"])),
                           category_orders={"Tranche": axe_5.ORDRE_EXP})
        fig.update_traces(marker_line=dict(color="white", width=0.5))
        fig.update_layout(template="plotly_white", xaxis_title="Années de pratique (plafonnées à 50)",
                          yaxis_title="Répondants", height=340, bargap=0.05,
                          legend=dict(orientation="h", y=-0.3, title=None))
        st.plotly_chart(style_figure(fig), width="stretch")
        st.caption(legende(df2, "Tranche"))
        st.caption("Les pics réguliers (5, 10, 15, 20 ans…) suggèrent que beaucoup de répondants arrondissent leur réponse.")

    st.markdown("**Expérience selon l'âge** (chaque barre = 100 % des répondants de la tranche d'âge)")
    tab_ea, tailles_ea = axe_5.repartition_croisee(df2, "Age", "Tranche", ordre_colonnes=axe_5.ORDRE_EXP)
    tab_ea = tab_ea.drop(index=["Prefer not to say"], errors="ignore")
    if not tab_ea.empty:
        ages = [a for a in axe_5.ORDRE_AGE if a in tab_ea.index]
        lignes = tab_ea.loc[ages].reset_index().melt(id_vars="l", var_name="Expérience", value_name="Part (%)")
        lignes["Âge"] = lignes["l"].map(fr)
        couleurs_exp = dict(zip(axe_5.ORDRE_EXP, ["#E6DCFA", "#B39DEB", "#6841B8", "#2B1757"]))
        fig = px.bar(lignes, x="Part (%)", y="Âge", color="Expérience", orientation="h",
                     color_discrete_map=couleurs_exp, category_orders={"Expérience": axe_5.ORDRE_EXP},
                     hover_data={"Part (%)": ":.1f", "l": False})
        fig.update_traces(texttemplate="%{x:.0f}", textposition="inside", textfont=dict(size=10))
        fig.update_yaxes(categoryorder="array", categoryarray=[fr(a) for a in ages][::-1], title="")
        fig.update_xaxes(title="% des répondants de la tranche d'âge", ticksuffix=" %", range=[0, 100])
        fig.update_layout(barmode="stack", height=380, legend=dict(orientation="h", y=-0.3, title=None),
                          margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(style_figure(fig), width="stretch")
        st.caption(legende(df2[df2["Age"].notna()], "Tranche"))
        st.caption("Tranches d'âge de 30 répondants ou plus · « Préfère ne pas répondre » exclu.")

with t3:
    with st.container():
        tab_o, tailles_o = axe_5.outils_par_groupe(df2, "Tranche")
        tab_o = tab_o.reindex([t for t in axe_5.ORDRE_EXP if t in tab_o.index])
        if not tab_o.empty:
            outils = [c for c in tab_o.columns if c != "Au moins un outil d'IA"]
            tops = tab_o[outils].idxmax(axis=1)
            outil_max = tab_o[outils].mean().idxmax()
            if tops.nunique() == 1:
                st.markdown(f"#### {outil_max} : l'outil d'IA le plus utilisé, à tous les niveaux d'expérience")
            else:
                st.markdown(f"#### {outil_max} : l'outil d'IA le plus utilisé en moyenne, avec des différences selon l'expérience")
            lignes = (tab_o[outils].reset_index().rename(columns={tab_o.index.name or "index": "Tranche"})
                      .melt(id_vars="Tranche", var_name="Outil", value_name="Part (%)"))
            ordre_outils = list(tab_o[outils].mean().sort_values(ascending=False).index)
            fig = px.bar(lignes, x="Part (%)", y="Outil", color="Tranche", orientation="h", barmode="group",
                         color_discrete_map=dict(zip(axe_5.ORDRE_EXP, ["#C9B8F0", "#9875E5", "#6841B8", "#2B1757"])),
                         category_orders={"Outil": ordre_outils, "Tranche": axe_5.ORDRE_EXP},
                         hover_data={"Part (%)": ":.1f"})
            fig.update_xaxes(title="% des répondants de la tranche", ticksuffix=" %", range=[0, 100])
            fig.update_yaxes(title="")
            fig.update_layout(height=400, legend=dict(orientation="h", y=-0.25, title=None),
                              margin=dict(l=10, r=10, t=10, b=10))
            st.markdown("**Outils d'IA utilisés selon l'expérience**")
            st.plotly_chart(style_figure(fig), width="stretch")
            st.caption(legende(df2[df2["AISelect"].notna()], "Tranche"))
    if not tab_o.empty:
        st.caption("Plusieurs réponses possibles : un même répondant peut utiliser plusieurs outils.")

    st.caption("Associations observées, pas des causes. Seuls les groupes d'au moins 30 répondants sont affichés. "
               "Chaque trait indique l'intervalle de confiance à 95 %.")
    choix = {k: v for k, v in axe_5.CROISEMENTS_IA.items() if k in df2.columns}
    variable = st.selectbox("Croiser l'usage de l'IA avec", list(choix), format_func=choix.get, key="a5_croisement")
    cr_v = axe_5.ajouter_ic(axe_5.croisement_ia(df2, variable))
    if variable != "Tranche":
        cr_v = cr_v[~cr_v["Groupe"].isin(["Prefer not to say", "I don't know", "I don’t know"])]
    selon_v = {"Tranche": "l'expérience", "Age": "l'âge", "Role": "le rôle", "Education": "le niveau d'études",
               "OrgSize": "la taille de l'entreprise"}.get(variable, choix[variable].lower())
    if len(cr_v) >= 2:
        _h, _b = cr_v.iloc[0], cr_v.iloc[-1]
        if _h["IC bas (%)"] > _b["IC haut (%)"]:
            st.markdown(f"#### Selon {selon_v}, l'usage de l'IA va de {pct_fr(_b['Part utilisateurs IA (%)'])} "
                        f"à {pct_fr(_h['Part utilisateurs IA (%)'])} : écart établi")
        else:
            st.markdown(f"#### Selon {selon_v}, l'usage de l'IA varie peu : écart non établi")
    if len(cr_v):
        t = cr_v.copy()
        if variable in ORDRE_GROUPES:
            ordre_v = [o for o in ORDRE_GROUPES[variable] if o in t["Groupe"].values]
            t = t.set_index("Groupe").reindex(ordre_v).reset_index()
        else:
            t = t.head(10)  # rôles : les 10 parts les plus élevées, la plus haute en premier
        t["Groupe"] = t["Groupe"].map(fr)
        t["err_haut"] = t["IC haut (%)"] - t["Part utilisateurs IA (%)"]
        t["err_bas"] = t["Part utilisateurs IA (%)"] - t["IC bas (%)"]
        fig = px.scatter(t, x="Part utilisateurs IA (%)", y="Groupe", error_x="err_haut", error_x_minus="err_bas",
                         text=t["Part utilisateurs IA (%)"].map(pct_fr),
                         hover_data={"Effectif": True, "IC bas (%)": True, "IC haut (%)": True,
                                     "err_haut": False, "err_bas": False})
        fig.update_traces(marker=dict(size=14, color=VIOLET, line=dict(color="white", width=2)),
                          error_x=dict(color="#9875E5", thickness=3, width=0),
                          textposition="top center", textfont=dict(size=11, color="#30205E"))
        if part_ia == part_ia:
            fig.add_vline(x=part_ia, line_dash="dot", line_color=ORANGE,
                          annotation_text=f"Ensemble : {part_ia:.1f} %", annotation_position="top",
                          annotation_font=dict(color=ORANGE, size=11))
        fig.update_yaxes(categoryorder="array", categoryarray=list(t["Groupe"])[::-1], title="")
        fig.update_xaxes(title="% d'utilisateurs d'IA", ticksuffix=" %")
        fig.update_layout(height=max(320, 48 * len(t) + 100), margin=dict(l=10, r=20, t=30, b=10))
        st.plotly_chart(style_figure(fig), width="stretch")
        st.caption(legende(df2[repond_ia], variable))
        st.caption("Point = part d'utilisateurs d'IA · trait = intervalle de confiance à 95 % · "
                   "pointillés = ensemble du périmètre. L'axe ne part pas de 0 : ce sont des points, pas des barres.")
        haut_v, bas_v = cr_v.iloc[0], cr_v.iloc[-1]
        if len(cr_v) >= 2:
            etabli_v = haut_v["IC bas (%)"] > bas_v["IC haut (%)"]
            encadre(f"De {bas_v['Part utilisateurs IA (%)']} % ({fr(bas_v['Groupe'])}) "
                        f"à {haut_v['Part utilisateurs IA (%)']} % ({fr(haut_v['Groupe'])}). "
                        + ("Les intervalles ne se chevauchent pas : l'écart est établi." if etabli_v
                           else "Les intervalles se chevauchent : l'écart n'est pas établi."))
    else:
        st.info("Aucun groupe n'atteint 30 répondants pour ce croisement.")

    piv, eff = axe_5.matrice_ia(df2, "Role", "Tranche")
    if piv.size:
        piv = piv[[c for c in axe_5.ORDRE_EXP if c in piv.columns]]
        piv.index = [fr(i) for i in piv.index]
        _min, _max = piv.stack().idxmin(), piv.stack().idxmax()
        st.markdown(f"#### Selon le rôle et l'expérience, l'usage de l'IA va de {piv.loc[_min]:.0f} % "
                    f"({_min[0]}, {_min[1].lower()}) à {piv.loc[_max]:.0f} % ({_max[0]}, {_max[1].lower()})")
        fig = px.imshow(piv, text_auto=".0f", aspect="auto",
                        color_continuous_scale=[[0, "#B9A3EE"], [1, "#2B1757"]],
                        labels=dict(x="Tranche d'expérience", y="Rôle", color="% utilisateurs IA"))
        fig.update_traces(textfont=dict(color="white", size=13))
        fig.update_layout(template="plotly_white", height=max(320, 42 * len(piv) + 120))
        st.plotly_chart(style_figure(fig), width="stretch")
        st.caption(legende(df2[repond_ia & df2["Role"].notna()], "Tranche"))
        st.caption(f"Part (%) d'utilisateurs d'IA par rôle (8 plus fréquents) et tranche d'expérience · "
                   f"{fmt(int(eff.sum().sum()))} répondants dans les cases affichées · cases vides : moins de 30 répondants.")
    else:
        st.info("Effectifs insuffisants pour cette matrice.")

with t4:
    france_df = population.filtrer_france(brut)
    comp = axe_5.comparer_zones(brut, france_df)
    choisis = st.multiselect("Indicateurs", list(comp["indicateur"]), default=list(comp["indicateur"]), key="a5_zones")
    comp = comp[comp["indicateur"].isin(choisis)]
    if comp.empty:
        st.info("Choisis au moins un indicateur.")
    else:
        n_etablis = int(comp["écart établi"].sum())
        st.markdown("#### La France ne se distingue pas du reste du monde sur ces indicateurs" if n_etablis == 0
                    else f"#### La France se distingue du reste du monde sur {n_etablis} indicateur(s) sur {len(comp)}")
        fig = go.Figure()
        for _, l in comp.iterrows():
            fig.add_shape(type="line", x0=l["pct A"], x1=l["pct B"], y0=l["indicateur"], y1=l["indicateur"],
                          line=dict(color="#C9B8F0", width=4), layer="below")
        for zone_nom, suffixe, couleur in [("Monde", "A", "#9875E5"), ("France", "B", ORANGE)]:
            fig.add_trace(go.Scatter(
                x=comp[f"pct {suffixe}"], y=comp["indicateur"], mode="markers", name=zone_nom,
                marker=dict(size=15, color=couleur, line=dict(color="white", width=2)),
                error_x=dict(type="data", symmetric=False, array=comp[f"IC haut {suffixe}"] - comp[f"pct {suffixe}"],
                             arrayminus=comp[f"pct {suffixe}"] - comp[f"IC bas {suffixe}"], color=couleur, thickness=1.5),
                customdata=comp[f"n {suffixe}"],
                hovertemplate=zone_nom + " : %{x:.1f} %<br>%{customdata} répondants<extra></extra>"))
        fig.update_yaxes(categoryorder="array", categoryarray=list(comp["indicateur"])[::-1], title="")
        fig.update_xaxes(title="% des répondants ayant répondu", ticksuffix=" %")
        fig.update_layout(height=max(300, 60 * len(comp) + 80), legend=dict(orientation="h", y=1.06),
                          margin=dict(l=10, r=10, t=30, b=10))
        st.plotly_chart(style_figure(fig), width="stretch")
        st.caption("Population : répondants Monde et France · Enquête 2026 · "
                   "répondants volontaires : résultats non représentatifs de l'ensemble des développeurs.")
        st.caption("Répondants par indicateur (Monde / France) : " + " · ".join(
            f"{l['indicateur']} : {fmt(int(l['n A']))} / {fmt(int(l['n B']))}" for _, l in comp.iterrows()))
        st.caption("Trait fin = intervalle de confiance à 95 %. Cette comparaison ignore le bouton « France seulement ».")
        etablis = comp[comp["écart établi"]]
        if etablis.empty:
            encadre("Aucun écart entre la France et le monde n'est établi au seuil de 95 % pour les indicateurs choisis.")
        else:
            details = " ; ".join(f"{l['indicateur']} : {l['pct B']:.1f} % en France contre {l['pct A']:.1f} % dans le monde"
                                 for _, l in etablis.iterrows())
            encadre(f"{len(etablis)} écart(s) établi(s) sur {len(comp)} : {details}.")

with t5:
    st.markdown("#### Explorer : quels profils utilisent quels outils d'IA")
    e1, e2 = st.columns(2)
    profils_e = {**{"Tranche": "Tranche d'expérience"}, **{k: v for k, v in axe_5.CROISEMENTS_IA.items() if k != "Tranche"}}
    profils_e = {k: v for k, v in profils_e.items() if k in df2.columns}
    with e1:
        profil_e = st.selectbox("Profil", list(profils_e), format_func=profils_e.get, key="a5_explorer_profil")
    with e2:
        seuil = st.slider("Effectif minimal par case", 30, 300, 30, step=10, key="a5_explorer_seuil")
    carte, tailles_e = axe_5.outils_par_groupe(df2, profil_e, min_n=seuil)
    carte = carte.drop(index=["Prefer not to say", "I don't know", "I don’t know"], errors="ignore")
    if profil_e in ORDRE_GROUPES:
        carte = carte.reindex([g for g in ORDRE_GROUPES[profil_e] if g in carte.index])
    else:
        carte = carte.loc[tailles_e.reindex(carte.index).nlargest(12).index]
    if carte.empty:
        st.info("Aucun groupe n'atteint l'effectif minimal choisi.")
    else:
        effectif_e = [int(tailles_e.get(g, 0)) for g in carte.index]
        carte.index = [fr(g) for g in carte.index]
        fig = px.imshow(carte, text_auto=".0f", aspect="auto", zmin=0, zmax=100,
                        color_continuous_scale=[[0, "#F6F3FF"], [0.5, "#9875E5"], [1, "#2B1757"]],
                        labels=dict(x="", y="", color="%"))
        fig.update_xaxes(side="top")
        fig.update_layout(height=max(320, 46 * len(carte) + 120), margin=dict(l=10, r=10, t=40, b=10))
        st.plotly_chart(style_figure(fig), width="stretch")
        st.caption(legende(df2[df2["AISelect"].notna()], profil_e))
        maxi = carte.stack().idxmax()
        st.caption(f"Case la plus élevée : {maxi[1]} chez « {maxi[0]} » ({carte.loc[maxi]:.0f} %). "
                   f"Groupes de {seuil} répondants ou plus · plusieurs outils possibles par répondant.")
        with st.expander("Voir les données (effectifs par groupe)"):
            st.dataframe(carte.round(1).assign(Effectif=effectif_e), width="stretch")

with t6:
    chiffres = []
    if part_ia == part_ia:
        chiffres.append((f"{part_ia:.1f} %", "des répondants utilisent au moins un outil d'IA.", "#6841B8"))
    if len(age_t):
        chiffres.append((f"{age_t.iloc[0]['Part (%)']} %",
                         f"ont {fr(age_t.iloc[0]['Age'])}, la tranche d'âge la plus représentée.", "#6841B8"))
    if n_exp:
        top = exp_t.sort_values("Part (%)").iloc[-1]
        chiffres.append((f"{top['Part (%)']} %", f"sont « {top['Tranche']} » en programmation.", "#F39B38"))
    message = "L'usage de l'IA est répandu chez tous les profils de développeurs."
    detail = ""
    if len(cr) >= 2:
        hi, lo = cr.iloc[0], cr.iloc[-1]
        ecart = hi["Part utilisateurs IA (%)"] - lo["Part utilisateurs IA (%)"]
        etabli = hi["IC bas (%)"] > lo["IC haut (%)"]
        message = (f"Débutants comme expérimentés utilisent l'IA : l'écart entre tranches d'expérience "
                   f"n'est que de {ecart:.1f} points" + (", statistiquement établi mais modeste." if etabli
                                                        else ", et il n'est pas statistiquement établi."))
        verdict = ("les intervalles de confiance ne se chevauchent pas : l'écart est statistiquement établi, mais reste modeste"
                   if etabli else "les intervalles de confiance se chevauchent : l'écart n'est pas établi")
        detail = (f"Selon la tranche d'expérience, la part d'utilisateurs d'IA va de "
                  f"{lo['Part utilisateurs IA (%)']} % ({lo['Groupe']}) à {hi['Part utilisateurs IA (%)']} % ({hi['Groupe']}). "
                  f"Au seuil de 95 %, {verdict}. Il s'agit d'une association, non d'une cause.")
    bloc_retenir(chiffres, message)
    if detail:
        encadre(detail)

    st.write("")
    taux_global = 100 * df["AISelect"].notna().mean() if len(df) else float("nan")
    st.markdown(f"#### Qui manque ? {'Seuls ' if taux_global < 95 else ''}{taux_global:.0f} % des répondants "
                "ont répondu à la question sur les outils d'IA")
    choix_m = {"Tranche": "Tranche d'expérience", "Age": "Tranche d'âge", "OrgSize": "Taille de l'entreprise"}
    profil_m = st.radio("Taux de réponse selon", list(choix_m), format_func=choix_m.get, horizontal=True,
                        key="a5_non_reponse")
    tm = axe_5.taux_reponse(df2, profil_m)
    tm = tm[~tm["groupe"].isin(["Prefer not to say", "I don't know", "I don’t know"])]
    if len(tm):
        ordre_m = [fr(g) for g in ORDRE_GROUPES.get(profil_m, [])] or None
        tm = tm.assign(groupe=tm["groupe"].map(fr))
        st.plotly_chart(points_ic(tm, "taux (%)", "groupe", "IC bas", "IC haut", ordre_m, moyenne=taux_global,
                                  titre_x="% ayant répondu à la question sur les outils d'IA"), width="stretch")
        st.caption(f"Population : répondants ({zone}) · Enquête 2026 · {fmt(len(df))} répondants, dont "
                   f"{fmt(int(df['AISelect'].notna().sum()))} ont répondu à la question sur les outils d'IA · "
                   "répondants volontaires : résultats non représentatifs de l'ensemble des développeurs.")
        tri_m = tm.sort_values("taux (%)")
        encadre(f"Le taux de réponse va de {pct_fr(tri_m.iloc[0]['taux (%)'])} ({tri_m.iloc[0]['groupe']}) à "
                f"{pct_fr(tri_m.iloc[-1]['taux (%)'])} ({tri_m.iloc[-1]['groupe']}). La part d'utilisateurs d'IA est "
                "calculée sur ceux qui ont répondu ; on ne sait pas si les autres utilisent plus ou moins l'IA. "
                "S'y ajoute l'auto-sélection : les participants ont choisi de répondre à l'enquête.")

with st.expander("Méthode, population et limites"):
    st.markdown(
        "- Questions : `Age`, `Employment`, `Education`, `Role`, `OrgSize`, `YearsCode`, `AISelect` (outils d'IA utilisés).\n"
        "- Les parts sont calculées sur les répondants ayant répondu à chaque question.\n"
        "- « Utilise un outil d'IA » : toute réponse à AISelect autre que « I don't use AI tools ».\n"
        "- « Statut professionnel » peut contenir plusieurs réponses : une même personne peut apparaître dans plusieurs catégories.\n"
        "- Les tranches d'expérience (0-4, 5-9, 10-19, 20+ ans) sont un choix de regroupement, pas un seuil officiel.\n"
        "- Les années de pratique sont souvent arrondies (5, 10, 20 ans…), ce qui se voit dans l'histogramme.\n"
        "- Les intervalles de confiance à 95 % utilisent une approximation normale, valable pour ces effectifs.\n"
        "- Les croisements avec l'IA n'affichent que les groupes d'au moins 30 répondants.\n"
        "- Les libellés sont traduits en français ; les intitulés d'origine restent ceux du CSV.\n"
        "- Le périmètre (Monde ou France) est gardé en session : il reste le même en passant d'un axe à l'autre.\n"
        "- « Préfère ne pas répondre » et « Je ne sais pas » sont exclus des comparaisons entre groupes."
    )
