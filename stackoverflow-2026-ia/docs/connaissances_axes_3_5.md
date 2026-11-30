# Ce que l'exploration des axes 3 et 5 apprend au groupe

Auteur : Ayoub CHABBA. Détails et calculs : `notebooks/exploration_axe_3.ipynb` et `notebooks/exploration_axe_5.ipynb`.

## Sur les données

- **Base** : 30 903 réponses valides sur 39 266 reçues, 169 pays, enquête menée du 23 juin au 5 août 2026 ([méthodologie officielle](https://survey.stackoverflow.co/2026/methodology)).
- **Recrutement** : stackoverflow.com, le blog et une liste e-mail. Les répondants sont des volontaires proches de la communauté : ne jamais présenter une part comme celle de tous les développeurs.
- **Le schéma** (`survey_results_schema_2026.csv`) donne le texte exact de chaque question et son nombre de réponses : à lire avant tout calcul.

## Pièges rencontrés (utiles à tous les axes)

| Piège | Où | Comment le gérer |
| --- | --- | --- |
| Apostrophe typographique (’) au lieu de l'apostrophe droite (') | « I don’t use AI tools », « I don’t know » | Filtrer avec le motif `don.t` ; sinon le filtre ne trouve rien (100 % d'utilisateurs d'IA à tort). |
| Réponses multiples séparées par « ; » | `Employment`, `AISelect` | Découper avant de compter ; calculer les parts sur les personnes ayant répondu (la somme peut dépasser 100 %). |
| Valeurs non numériques | `YearsCode` (« Less than 1 year ») | `pd.to_numeric(..., errors="coerce")` et le signaler. |
| Réponses arrondies | `YearsCode` (pics à 5, 10, 15, 20 ans) | Le mentionner comme limite des données déclarées. |
| Colonnes renommées | `EdLevel` devenu `Education` en 2026 | Vérifier les noms dans le schéma avant de coder. |
| Petits groupes en France | Croisements par âge, rôle, taille | Ne comparer que des groupes d'au moins 30 répondants, avec un intervalle de confiance à 95 %. |

## Contrôle avec la restitution officielle

Nos chiffres retrouvent ceux publiés par Stack Overflow ([section IA](https://survey.stackoverflow.co/2026/ai), [méthodologie](https://survey.stackoverflow.co/2026/methodology), consultées le 30 novembre 2026) :

| Indicateur | Restitution officielle |
| --- | --- |
| Confiance « si je peux vérifier » | 48,0 % |
| Opinion favorable (très + plutôt) | 62,0 % |
| Âge 25-34 ans | 30,0 % |

Les tableaux complets de comparaison sont dans les notebooks.

## Attention aux comparaisons faciles

- La restitution annonce plus de 87 % de répondants avec « un certain niveau de confiance », contre 31 % l'année précédente. Les deux questions ne sont pas formulées pareil : sans harmonisation écrite, le sujet interdit de comparer 2025 et 2026.
- « Ne pas utiliser l'IA » n'a pas le même sens selon la question (`AISelect` ou les questions d'usage quotidien) : toujours préciser la question et la base.
