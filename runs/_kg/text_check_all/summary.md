# Contrôle textuel déterministe des extractions LLM

217 articles : 10 articles de développement exclus. Unité : entité normalisée distincte par article.

Colonnes : extraits ; Unknown (abstention) ; à part (métriques hors périmètre, et éléments évalués trouvés seulement dans le texte, laissés au juge) ; évalués = dénominateur ; erreurs : non trouvés, rejetés par la normalisation, mauvais type ; précision d'extraction ; dont part confirmée par la fenêtre ; rappel relatif (union des trois runs). La présence d'un nom ne prouve pas son rôle (bon tableau, bonne ligne) : c'est le juge LLM.

## opus-5-5_v3.1

| catégorie | extraits | Unknown | à part | évalués | non trouvés | rejetés | mauvais type | précision % | dont fenêtre % | rappel % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| task | 252 | 0 | 0 | 252 | 4 | 0 | 0 | 98.4 | 1.2 | 98.8 |
| dataset | 785 | 0 | 2 | 783 | 19 | 6 | 0 | 96.8 | 1.7 | 97.7 |
| metric | 813 | 0 | 20 | 793 | 9 | 0 | 0 | 98.9 | 4.9 | 96.8 |
| kge-eval | 2279 | 16 | 27 | 2236 | 38 | 25 | 1 | 97.1 | 2.7 | 93.9 |
| ns-eval | 540 | 191 | 43 | 306 | 12 | 14 | 0 | 91.5 | 4.2 | 85.9 |
| kge-body | 3131 | 0 | 4 | 3127 | 14 | 30 | 1 | 98.6 | 0.9 | 96.2 |
| ns-body | 686 | 0 | 0 | 686 | 3 | 8 | 1 | 98.3 | 1.3 | 85.0 |
| optimizer | 188 | 0 | 0 | 188 | 3 | 0 | 0 | 98.4 | 0.0 | 92.5 |
| loss | 272 | 0 | 0 | 272 | 26 | 0 | 0 | 90.4 | 1.5 | 70.5 |
| hardware | 110 | 0 | 0 | 110 | 1 | 0 | 0 | 99.1 | 5.5 | 83.8 |
| code | 109 | 0 | 0 | 109 | 0 | 0 | 0 | 100.0 | 0.0 | 99.1 |

## deepseek-v4-pro-0813_v3.1

| catégorie | extraits | Unknown | à part | évalués | non trouvés | rejetés | mauvais type | précision % | dont fenêtre % | rappel % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| task | 253 | 0 | 0 | 253 | 6 | 0 | 0 | 97.6 | 1.2 | 98.8 |
| dataset | 770 | 0 | 3 | 767 | 16 | 3 | 0 | 97.5 | 1.2 | 97.0 |
| metric | 821 | 0 | 24 | 797 | 8 | 0 | 0 | 99.0 | 4.9 | 97.9 |
| kge-eval | 2262 | 15 | 23 | 2224 | 27 | 40 | 1 | 96.9 | 3.0 | 93.9 |
| ns-eval | 554 | 190 | 41 | 323 | 23 | 28 | 0 | 84.2 | 3.1 | 83.4 |
| kge-body | 2939 | 0 | 7 | 2932 | 14 | 28 | 0 | 98.6 | 1.0 | 90.8 |
| ns-body | 618 | 0 | 0 | 618 | 5 | 12 | 1 | 97.1 | 2.3 | 76.0 |
| optimizer | 190 | 0 | 0 | 190 | 4 | 0 | 0 | 97.9 | 0.0 | 94.4 |
| loss | 256 | 0 | 0 | 256 | 19 | 0 | 0 | 92.6 | 3.1 | 68.9 |
| hardware | 108 | 0 | 0 | 108 | 1 | 0 | 0 | 99.1 | 5.6 | 83.6 |
| code | 106 | 0 | 0 | 106 | 0 | 0 | 0 | 100.0 | 0.0 | 97.2 |

## gemma-4-31b_v3.1

| catégorie | extraits | Unknown | à part | évalués | non trouvés | rejetés | mauvais type | précision % | dont fenêtre % | rappel % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| task | 254 | 0 | 0 | 254 | 5 | 5 | 0 | 96.1 | 1.2 | 97.2 |
| dataset | 799 | 0 | 0 | 799 | 15 | 30 | 0 | 94.4 | 1.5 | 97.2 |
| metric | 828 | 0 | 30 | 798 | 8 | 0 | 0 | 99.0 | 4.9 | 97.5 |
| kge-eval | 2198 | 12 | 34 | 2152 | 24 | 35 | 2 | 97.2 | 1.8 | 90.4 |
| ns-eval | 564 | 188 | 49 | 327 | 12 | 46 | 0 | 82.3 | 2.4 | 82.5 |
| kge-body | 2992 | 0 | 4 | 2988 | 17 | 27 | 4 | 98.4 | 0.8 | 91.8 |
| ns-body | 647 | 0 | 0 | 647 | 4 | 10 | 2 | 97.5 | 3.1 | 79.6 |
| optimizer | 198 | 0 | 0 | 198 | 3 | 0 | 0 | 98.5 | 0.0 | 97.5 |
| loss | 291 | 0 | 0 | 291 | 12 | 0 | 0 | 95.9 | 2.1 | 79.9 |
| hardware | 130 | 0 | 0 | 130 | 4 | 0 | 0 | 96.9 | 5.4 | 96.9 |
| code | 110 | 0 | 0 | 110 | 0 | 0 | 0 | 100.0 | 0.0 | 100.0 |

## Manqués par les trois runs (candidats à arbitrer)

| catégorie | candidats |
|---|---:|
| task | 1 |
| dataset | 52 |
| metric | 2 |
| kge-eval | 188 |
| ns-eval | 57 |
| kge-body | 420 |
| ns-body | 410 |
| optimizer | 15 |
| loss | 172 |
| hardware | 11 |
