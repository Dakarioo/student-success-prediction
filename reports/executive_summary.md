# Synthèse décisionnelle — Prédiction du parcours académique des étudiants

**Livrable 2 de la SAÉ 5.03 — Synthèse décisionnelle**
**Auteurs :** à renseigner par le binôme · **Date :** 11 décembre 2026

## 1. Contexte

Ce projet pédagogique étudie dans quelle mesure les informations disponibles à l’inscription et jusqu’à la fin du deuxième semestre permettent d’anticiper le statut d’un étudiant à l’échéance normale de sa formation. Le fichier fourni pour l’exercice contient 4 504 lignes et 33 variables. Certaines données sont partiellement simulées ; les résultats ne décrivent donc pas nécessairement une population réelle.

## 2. Problématique

Peut-on distinguer les étudiants qui abandonneront, resteront encore inscrits (« En cours ») ou obtiendront leur diplôme, tout en évaluant chaque classe avec rigueur et sans qu’une prédiction devienne une décision automatique ?

## 3. Difficultés rencontrées

L’audit a relevé 80 copies exactes de lignes. Elles ont été retirées avant la séparation, laissant 4 424 étudiants avec des identifiants uniques. Cinq colonnes quantitatives étaient enregistrées en texte (avec des marqueurs `ND`, `?`, `Non renseigné` et quelques décimales à virgule) et ont nécessité une conversion. Des valeurs sont manquantes (jusqu’à 2,9 %) et quelques dizaines d’incohérences existent entre UE inscrites, créditées et validées. Les classes sont nettement déséquilibrées : 49,9 % « Diplômé », 32,1 % « Abandon » et 17,9 % « En cours ».

## 4. Solution étudiée

Les 4 424 étudiants ont été séparés de façon stratifiée en apprentissage (80 %, soit 3 539 étudiants) et test (20 %, soit 885 étudiants, graine 42). L’imputation et l’encodage (ainsi que la mise à l’échelle pour KNN) sont intégrés aux pipelines et ajustés uniquement au sein des plis. Cinq approches (référence élémentaire, KNN, CART, Random Forest et XGBoost) ont été comparées sur les mêmes 5 plis stratifiés, puis leurs hyperparamètres ont été explorés par boucles explicites (sans `GridSearchCV`). Le F1-score macro a été retenu avant optimisation afin d’accorder le même poids aux trois classes.

Le modèle retenu par validation croisée selon le F1 macro est **XGBoost à 150 itérations** (F1 macro moyen : **0,6784** ; écart-type : **0,0207**), très proche de **Random Forest à 100 arbres** (**0,6767 ± 0,0106**), qui obtient par ailleurs la meilleure exactitude en validation croisée (76,7 % contre 75,3 %).

## 5. Résultats sur le jeu de test

Le jeu de test (885 étudiants) a été utilisé une seule fois pour évaluer le modèle retenu. **XGBoost (`n_estimators=150`)** atteint une exactitude globale de **77,4 %**, un **F1 macro de 0,6947** et un F1 pondéré de **0,7629**.

| Statut | Précision | Rappel | F1 | Effectif test |
|---|---:|---:|---:|---:|
| Abandon | 0,822 | 0,782 | 0,801 | 284 |
| En cours | 0,500 | 0,365 | 0,422 | 159 |
| Diplômé | 0,812 | 0,916 | 0,861 | 442 |

Le modèle reconnaît nettement mieux les diplômés (F1 = 0,861) et les abandons (F1 = 0,801) que les étudiants encore « En cours » (F1 = 0,422). Près de deux tiers des étudiants « En cours » (101 sur 159) sont confondus avec « Diplômé » (62 cas) ou « Abandon » (39 cas) ; cette faiblesse interdit d’utiliser ce modèle pour orienter seul une décision individuelle.

## 6. Interprétation

D’après l’analyse par permutation (calculée en baisse de F1 macro sur le jeu de test), les facteurs les plus associés aux prédictions concernent les UE validées au semestre 2 (`ue_validees_s2`), le statut à jour des frais de scolarité (`frais_scolarite_a_jour`), les UE validées au semestre 1 (`ue_validees_s1`) et la note moyenne du semestre 2 (`note_moyenne_s2`). Cette importance traduit une association statistique avec les prédictions, et **non une preuve de causalité**.

## 7. Limites

Les données sont partiellement simulées, proviennent d’un seul fichier pédagogique et comportent des valeurs manquantes ainsi que des incohérences. La classe minoritaire « En cours » reste difficile à identifier (rappel de 36,5 %). Les variables socio-économiques (`boursier`, `dette_inscription`, `frais_scolarite_a_jour`) exposent à un risque de reproduction d’inégalités ou de stigmatisation. Les résultats ne sont pas transposables à une cohorte réelle sans validation externe.

## 8. Recommandations

Ne pas utiliser ce modèle pour prendre ou automatiser une décision concernant un étudiant. À titre exploratoire et humainement encadré, les équipes pédagogiques peuvent suivre des indicateurs simples dès le S1 et le S2 (faible validation d’UE, absence aux évaluations) pour proposer un accompagnement volontaire. Toute démarche opérationnelle réelle exigerait des données non simulées sur plusieurs promotions, une analyse d’équité, une validation externe et une définition claire des coûts d’erreur avec les responsables académiques.

---

*Travail pédagogique : ce modèle ne constitue pas un outil de décision opérationnel.*
