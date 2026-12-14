# Protocole du juge LLM des configurations (NS4KGE V3)

## But

Vérifier, pour chaque configuration extraite des tableaux, que son score existe dans le
tableau et qu'il est attaché à la bonne combinaison (tâche, dataset, métrique, modèle KGE,
méthode NS). Le juge sert uniquement à repérer les configurations hallucinées ou mal
placées. Il ne vérifie pas :
- les noms d'entités (contrôle textuel déterministe, déjà fait) ;
- le texte : méthodes et modèles proposés ou mentionnés, losses, optimiseurs, hardware,
  dépôts de code (union des éléments confirmés dans le texte) ;
- les réglages numériques (epochs, ratio NS, lr, batch, dimension) : non vérifiés, pris
  chez Opus.

## Entrées

- Trois runs d'extraction v3.1 sur 217 articles : Opus 5.5, DeepSeek V4 Pro, Gemma 4 31B.
- Configurations : les lignes de `tables.json` de chaque run, après la normalisation du
  pipeline (liste fermée de 6 tâches, faux datasets et métriques hors périmètre retirés,
  AUC lu comme AUC-PR sur Countries, alias des noms). Les lignes rejetées par la
  normalisation sont déjà comptées comme erreurs par le contrôle textuel et ne sont pas
  envoyées au juge.
- Union dédupliquée des trois runs. Clé : (article, tâche, dataset, métrique, modèle KGE,
  méthode NS, score). Les noms sont normalisés, donc « H@10 » et « Hits@10 » donnent la
  même configuration. 13 149 configurations distinctes : 5 835 extraites par les trois
  LLM, 2 572 par deux, 4 742 par un seul. 214 articles en ont ; au plus 257 par article.
- Une configuration est jugée une seule fois ; son verdict est reporté sur chaque LLM qui
  l'a extraite. Le juge ne sait ni quel LLM l'a extraite, ni combien de LLM sont d'accord,
  ni le résultat du contrôle textuel.

## Ce que voit le juge (un appel par article)

0. Le même contexte que les extracteurs : les noms de modèles et de méthodes trouvés dans
   le texte (union des trois runs, sans dire qui les a trouvés), pour les abréviations.
1. Les tableaux de résultats de l'article, en Markdown/HTML brut, exactement ceux que les
   extracteurs ont lus (même chargeur), avec leurs légendes. Pas le reste du texte.
2. La liste des configurations de l'article, une par ligne :
   `id | dataset | métrique | modèle | méthode NS | score`, regroupées par tâche.
   Noms affichés : libellé canonique pour la tâche, le dataset et la métrique ; pour le
   modèle et la méthode NS, l'écriture d'Opus si Opus l'a extraite, sinon celle d'un autre
   run. Ids séquentiels, ordre mélangé de façon déterministe.
3. Les consignes (reprises du protocole du poster ISWC, adaptées) :
   - (A) le score existe-t-il quelque part dans les tableaux ?
   - (B) est-il dans la bonne cellule : (dataset, métrique, modèle) et méthode NS
     cohérente ?
   - Lecture des en-têtes à plusieurs niveaux (colspan, rowspan), abréviations
     (H@10 = Hits@10, MR ≠ MRR), égalité numérique souple (pourcentage, zéros finaux,
     arrondi) mais pas de changement d'échelle.
   - Scores bruts et filtrés : quand un tableau donne les deux (MRR et fMRR), MRR, MR et
     Hits@k de la liste désignent les scores filtrés (convention du KG).
   - Méthode NS « Unknown » toujours acceptée (les tableaux n'ont souvent pas de colonne
     NS). Une méthode NS nommée n'est fausse que si le tableau la contredit clairement.
   - Ligne de la méthode proposée (« Ours », acronyme du papier) et sous-lignes par
     méthode NS : associer (modèle, NS) à la bonne sous-ligne.

## Sortie du juge

Rapport par exception : un tableau JSON qui ne contient que les configurations non
confirmées. Une configuration absente du tableau est confirmée (Supported).

```json
[{"id": 12, "verdict": "contradicted", "exists": true, "why": "value is WN18RR, not FB15k-237"},
 {"id": 40, "verdict": "unverifiable", "exists": false, "why": "table header garbled"}]
```

- `contradicted` + `exists: true` : vrai score, mauvaise combinaison (mal placé).
- `contradicted` + `exists: false` : score absent des tableaux (halluciné).
- `unverifiable` : le tableau est illisible ou ambigu (problème de parsing ou de source),
  compté à part, ni juste ni faux.

## Canari : un par article

Une fausse configuration, indiscernable des vraies (même format, id séquentiel, position
aléatoire), est ajoutée à chaque article qui a au moins une configuration. Construction
déterministe, dans cet ordre de priorité :

1. Échange de dataset : deux configurations de même (métrique, modèle), de datasets et de
   scores différents ; le canari garde le vrai score de l'une avec le dataset de l'autre.
   Le score existe donc dans le tableau, mais à la mauvaise place : c'est l'erreur la plus
   difficile à voir.
2. À défaut, échange de modèle : même (dataset, métrique), modèle de la ligne voisine.
3. À défaut, score inventé (vrai score × 0,7).

Le canari est faux par construction, et non parce qu'il est absent de l'union : la case
qu'il désigne a une valeur connue (celle de la configuration source), différente de la
sienne. Ce n'est donc jamais une vraie case du tableau que les LLM n'auraient pas extraite
(hors top 3). Les configurations sources sont prises parmi celles extraites par les trois
LLM, les plus sûres. Un canari qui coïnciderait malgré tout avec une configuration de
l'union est remplacé par le candidat suivant.

Le juge ne vérifie pas la règle de sélection (top 3 par tâche, dataset et métrique, plus
un score par composant) : elle est réappliquée par le code. Une ligne juste mais hors top 3
est confirmée. Canari attrapé = rapporté `contradicted`. Le taux de canaris attrapés
(sur 214) est publié : il montre que le juge ne valide pas tout.

## Modèle et exécution

- Juge : `openai/gpt-6.2-sol` via OpenRouter (autre famille que les trois extracteurs),
  effort de raisonnement moyen, seed fixée. Coût estimé : 8 à 15 $ (≈ 0,8 M tokens en
  entrée, sortie surtout du raisonnement).
- Test d'abord sur 3 articles (coût réel, format de sortie, canaris), puis le reste.
- Reprise possible : un article déjà jugé n'est pas renvoyé. Chaque appel est archivé
  (prompt, réponse brute, tokens, coût, modèle servi).

## Mesures

- Par LLM, sur les 206 articles communs hors développement (10 articles de développement
  exclus, A244 absent chez DeepSeek) : part des configurations confirmées, mal placées,
  hallucinées, invérifiables. Aussi par niveau d'accord (extraites par 1, 2 ou 3 LLM).
- Taux de canaris attrapés.
- Pour le KG (217 articles) : on garde toutes les configurations confirmées, quel que soit
  le LLM qui les a extraites, sans réappliquer la sélection top 3 (elle ne servait qu'à
  borner la sortie des extracteurs). Les contredites et les invérifiables sont retirées
  (décision d'Ilyes, 14/12) ; leur nombre est publié.

## Contrôle humain ensuite (Ilyes)

- Les configurations contredites et invérifiables : contrôle de toutes, ou d'un
  échantillon si elles sont trop nombreuses.
- Un échantillon d'environ 150 configurations confirmées, réparties entre 1, 2 et 3 LLM
  d'accord, vérifiées dans le PDF : estime ce que le juge laisse passer. Résultats
  pondérés par la taille de chaque groupe.

## Historique

- Passage 1 (archivé dans `judge_pass1/`) : sans contexte ni règle des scores filtrés ;
  A240 entièrement signalé à tort (scores filtrés extraits sous « MRR »), 31 articles en
  erreur 429. Remplacé par le passage 2, identique pour tous les articles.
