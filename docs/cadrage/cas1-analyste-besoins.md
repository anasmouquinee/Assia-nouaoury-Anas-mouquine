# Fiche de cadrage : Agent Analyste et Spécification des Besoins

> Remplir chaque rubrique en une à trois phrases. Les rubriques marquées (obligatoire) sont vérifiées par `pytest`.

## Besoin en une phrase (obligatoire)
Classifier la demande logicielle de l'utilisateur et extraire automatiquement les spécifications, le domaine applicatif et les entités cibles à partir d'un prompt textuel.

## Utilisateur final (obligatoire)
Les élèves ingénieurs et développeurs souhaitant prototyper ou cadrer rapidement une application logicielle complète.

## Approche retenue (obligatoire)

Cocher une seule case :

- [ ] Règles métier
- [x] Machine learning
- [ ] RAG
- [ ] Modèle génératif seul

## Justification (obligatoire, citer au moins deux critères de la grille : (a) données étiquetées, (b) vérifiabilité, (c) coût par requête, (d) conséquence d'une erreur)
(a) Nous disposons d'un jeu de données étiqueté associant les requêtes utilisateurs aux domaines logiciels, intentions et entités cibles permettant d'entraîner un pipeline d'apprentissage supervisé. (b) Le modèle de Machine Learning offre une prédictibilité et une vérifiabilité fortes grâce aux probabilités de classe et aux métriques d'évaluation (F1-score). (c) L'inférence d'un modèle local sérialisé (.joblib) assure un coût par requête nul et une exécution instantanée en local sans dépendre d'APIs externes.

## Données nécessaires et leur origine (obligatoire)
Jeu de données d'ingénierie logicielle étiqueté (`data/sample/software_prompts.json` et `data/dataset.json`) comportant les requêtes textuelles, les domaines d'application, les schémas attendus et les labels d'architecture.

## Métrique de succès et seuil d'acceptation (obligatoire)
Exactitude de classification (Accuracy) supérieure à 85 % et F1-score macro supérieur à 0.80 sur l'ensemble de test indépendant.

## Conséquence d'une erreur et validation humaine prévue (obligatoire)
Une mauvaise classification de domaine peut orienter l'architecture vers des schémas inappropriés ; l'interface permet à l'utilisateur de confirmer ou corriger la classification avant l'étape suivante.

## Risques éthiques ou de confidentialité (obligatoire)
Biais potentiel du modèle envers certains domaines prédominants dans le jeu d'entraînement, et traitement local strict garantissant la confidentialité absolue du code source.

## Approche écartée et pourquoi (facultatif)
Les APIs de LLM fermées externes ont été écartées car elles créent une dépendance non maîtrisée, un coût récurrent et ne répondent pas à l'objectif pédagogique d'entraîner et de déployer notre propre modèle de Machine Learning.
