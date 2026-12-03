# Synthèse décisionnelle — Prédiction du parcours académique des étudiants

**Livrable 2 de la SAÉ 5.03 — version de travail**
**Auteurs :** à renseigner · **Date :** 3 décembre 2026

## 1. Contexte

Ce projet pédagogique étudie si les informations disponibles à l’inscription et jusqu’à la fin du deuxième semestre peuvent aider à anticiper le statut d’un étudiant à l’échéance normale de sa formation. Le fichier fourni pour l’exercice contient 4 504 lignes et 33 variables. Certaines données sont simulées ; les résultats ne décrivent donc pas nécessairement une population réelle.

## 2. Problématique

Peut-on distinguer les étudiants qui abandonneront, resteront en cours ou obtiendront leur diplôme, sans qu’une prédiction devienne une décision automatique à leur sujet ?

## 3. Difficultés rencontrées

L’audit a relevé 80 copies exactes de lignes. Elles ont été retirées avant la séparation, ce qui laisse 4 424 étudiants avec des identifiants uniques. Plusieurs colonnes quantitatives étaient enregistrées en texte et nécessitaient une conversion. Des valeurs sont manquantes ; des incohérences existent entre certaines UE inscrites et validées. Les classes sont déséquilibrées : 50,0 % « Diplômé », 32,1 % « Abandon » et 17,9 % « En cours ».

## 4. Solution étudiée

Les données ont été séparées en apprentissage et test (80/20, graine 42). Imputation et encodage sont intégrés aux pipelines et ajustés au sein des plis. Cinq configurations de référence ont été comparées en validation croisée stratifiée à cinq plis ; les hyperparamètres des quatre modèles ont ensuite été testés par boucles explicites. Le F1 macro a servi à la sélection afin de donner le même poids aux trois classes.

Le modèle retenu par validation croisée est une forêt aléatoire de 100 arbres (F1 macro moyen : 0,677 ; écart-type : 0,011). La configuration XGBoost la mieux classée obtient 0,676 (écart-type : 0,019), un résultat proche de celui de la forêt aléatoire.

## 5. Résultats sur le jeu test

Le jeu test a été réservé à une évaluation finale unique. La forêt aléatoire atteint une exactitude de 76,7 % et un F1 macro de 0,679.

| Statut | Précision | Rappel | F1 | Effectif test |
|---|---:|---:|---:|---:|
| Abandon | 0,840 | 0,757 | 0,796 | 284 |
| En cours | 0,544 | 0,308 | 0,394 | 159 |
| Diplômé | 0,770 | 0,939 | 0,846 | 442 |

Le modèle reconnaît nettement mieux les diplômés que les étudiants encore en cours. Il manque près de sept étudiants « En cours » sur dix dans ce test ; cette faiblesse interdit d’utiliser seul son résultat pour orienter une décision individuelle.

## 6. Interprétation

Les variables les plus importantes dans la forêt aléatoire concernent les UE validées et les moyennes des deux semestres. Cette importance est une association avec les prédictions, pas une preuve de causalité. Elle peut aussi favoriser les variables numériques et doit être complétée par une analyse dédiée.

## 7. Limites

Les données sont partiellement simulées, proviennent d’un seul jeu fourni pour l’exercice et comportent des valeurs manquantes et incohérences. La classe « En cours » reste difficile à reconnaître. Les variables socio-économiques peuvent reproduire des inégalités ou stigmatiser. Les résultats ne sont pas généralisables à une population réelle sans validation externe.

## 8. Recommandations

Ne pas utiliser ce modèle pour prendre ou automatiser une décision concernant un étudiant. Dans le cadre de l’exercice, il peut servir à illustrer l’évaluation multiclasse et ses limites. Toute étude réelle exigerait des données représentatives, une analyse d’équité, une validation indépendante, une revue humaine et une définition claire des conséquences d’une erreur.

---

*Travail pédagogique : ce modèle ne constitue pas un outil de décision opérationnel.*
