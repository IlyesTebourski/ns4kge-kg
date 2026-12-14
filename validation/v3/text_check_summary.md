# Contrôle textuel déterministe des extractions LLM

206 articles : 10 articles de développement exclus, absents d'un run : A244. Unité : entité normalisée distincte par article.

Colonnes : extraits ; Unknown (abstention) ; à part (métriques hors périmètre, et éléments évalués trouvés seulement dans le texte, laissés au juge) ; évalués = dénominateur ; erreurs : non trouvés, rejetés par la normalisation, mauvais type ; précision d'extraction ; dont part confirmée par la fenêtre ; rappel relatif (union des trois runs). La présence d'un nom ne prouve pas son rôle (bon tableau, bonne ligne) : c'est le juge LLM.

## opus-5-5_v3.1

| catégorie | extraits | Unknown | à part | évalués | non trouvés | rejetés | mauvais type | précision % | dont fenêtre % | rappel % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| task | 241 | 0 | 0 | 241 | 3 | 0 | 0 | 98.8 | 1.2 | 98.8 |
| dataset | 731 | 0 | 2 | 729 | 11 | 6 | 0 | 97.7 | 1.2 | 97.7 |
| metric | 776 | 0 | 20 | 756 | 9 | 0 | 0 | 98.8 | 5.2 | 96.6 |
| kge-eval | 2162 | 15 | 24 | 2123 | 35 | 25 | 1 | 97.1 | 2.7 | 93.6 |
| ns-eval | 507 | 182 | 41 | 284 | 12 | 14 | 0 | 90.8 | 3.5 | 85.7 |
| kge-body | 2985 | 0 | 4 | 2981 | 12 | 28 | 1 | 98.6 | 1.0 | 96.1 |
| ns-body | 645 | 0 | 0 | 645 | 2 | 8 | 1 | 98.3 | 1.4 | 84.8 |
| optimizer | 177 | 0 | 0 | 177 | 3 | 0 | 0 | 98.3 | 0.0 | 92.1 |
| loss | 258 | 0 | 0 | 258 | 26 | 0 | 0 | 89.9 | 1.6 | 70.5 |
| hardware | 99 | 0 | 0 | 99 | 1 | 0 | 0 | 99.0 | 5.1 | 84.5 |
| code | 102 | 0 | 0 | 102 | 0 | 0 | 0 | 100.0 | 0.0 | 99.0 |

## deepseek-v4-pro-0813_v3.1

| catégorie | extraits | Unknown | à part | évalués | non trouvés | rejetés | mauvais type | précision % | dont fenêtre % | rappel % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| task | 243 | 0 | 0 | 243 | 5 | 0 | 0 | 97.9 | 1.2 | 98.8 |
| dataset | 720 | 0 | 3 | 717 | 8 | 3 | 0 | 98.5 | 0.7 | 96.8 |
| metric | 788 | 0 | 24 | 764 | 8 | 0 | 0 | 99.0 | 5.1 | 97.8 |
| kge-eval | 2163 | 15 | 20 | 2128 | 24 | 39 | 1 | 97.0 | 3.0 | 93.7 |
| ns-eval | 523 | 182 | 40 | 301 | 23 | 28 | 0 | 83.1 | 2.3 | 83.1 |
| kge-body | 2835 | 0 | 7 | 2828 | 13 | 26 | 0 | 98.6 | 1.0 | 91.2 |
| ns-body | 583 | 0 | 0 | 583 | 5 | 12 | 1 | 96.9 | 2.2 | 75.5 |
| optimizer | 181 | 0 | 0 | 181 | 3 | 0 | 0 | 98.3 | 0.0 | 94.2 |
| loss | 246 | 0 | 0 | 246 | 19 | 0 | 0 | 92.3 | 3.3 | 69.0 |
| hardware | 99 | 0 | 0 | 99 | 1 | 0 | 0 | 99.0 | 6.1 | 84.5 |
| code | 100 | 0 | 0 | 100 | 0 | 0 | 0 | 100.0 | 0.0 | 97.1 |

## gemma-4-31b_v3.1

| catégorie | extraits | Unknown | à part | évalués | non trouvés | rejetés | mauvais type | précision % | dont fenêtre % | rappel % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| task | 243 | 0 | 0 | 243 | 4 | 5 | 0 | 96.3 | 1.2 | 97.1 |
| dataset | 744 | 0 | 0 | 744 | 7 | 30 | 0 | 95.0 | 1.1 | 97.0 |
| metric | 791 | 0 | 30 | 761 | 8 | 0 | 0 | 98.9 | 5.1 | 97.4 |
| kge-eval | 2083 | 11 | 30 | 2042 | 21 | 35 | 2 | 97.2 | 1.7 | 90.1 |
| ns-eval | 531 | 179 | 47 | 305 | 12 | 46 | 0 | 81.0 | 1.6 | 82.1 |
| kge-body | 2851 | 0 | 4 | 2847 | 15 | 26 | 4 | 98.4 | 0.9 | 91.6 |
| ns-body | 608 | 0 | 0 | 608 | 3 | 10 | 2 | 97.5 | 3.0 | 79.3 |
| optimizer | 187 | 0 | 0 | 187 | 3 | 0 | 0 | 98.4 | 0.0 | 97.4 |
| loss | 273 | 0 | 0 | 273 | 12 | 0 | 0 | 95.6 | 2.2 | 79.3 |
| hardware | 114 | 0 | 0 | 114 | 2 | 0 | 0 | 98.2 | 5.3 | 96.6 |
| code | 103 | 0 | 0 | 103 | 0 | 0 | 0 | 100.0 | 0.0 | 100.0 |

## Manqués par les trois runs (candidats à arbitrer)

| catégorie | candidats |
|---|---:|
| task | 1 |
| dataset | 45 |
| metric | 2 |
| kge-eval | 179 |
| ns-eval | 54 |
| kge-body | 391 |
| ns-body | 380 |
| optimizer | 15 |
| loss | 156 |
| hardware | 11 |
