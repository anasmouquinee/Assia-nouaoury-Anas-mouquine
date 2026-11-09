# Fiche de cadrage : Agent Analyste et Spécification des Besoins

> Remplir chaque rubrique en une à trois phrases. Les rubriques marquées (obligatoire) sont vérifiées par `pytest`.

## Besoin en une phrase (obligatoire)
Transformer une demande utilisateur informelle en un cahier des charges structuré contenant user stories et critères d'acceptation vérifiables.

## Utilisateur final (obligatoire)
Les élèves ingénieurs et développeurs souhaitant prototyper ou cadrer rapidement une application logicielle complète.

## Approche retenue (obligatoire)

Cocher une seule case :

- [ ] Règles métier
- [ ] Machine learning
- [ ] RAG
- [x] Modèle génératif seul

## Justification (obligatoire, citer au moins deux critères de la grille : (a) données étiquetées, (b) vérifiabilité, (c) coût par requête, (d) conséquence d'une erreur)
Le besoin ne dispose pas de (a) données étiquetées préalables pour entraîner un classifieur supervisé, et la diversité des demandes en langage naturel exige la flexibilité sémantique d'un modèle génératif. Par ailleurs, la (b) vérifiabilité est garantie par un format de sortie strict (JSON Schema et SPEC.md) validé par l'orchestrateur avant transmission.

## Données nécessaires et leur origine (obligatoire)
Demandes textuelles brutes saisies par l'utilisateur (ex. : « Créer une API de gestion des étudiants ») complétées par des templates de spécification d'ingénierie logicielle.

## Métrique de succès et seuil d'acceptation (obligatoire)
Taux de complétude des spécifications supérieur à 95 % (présence obligatoire des rubriques objectifs, périmètre, modèles et critères d'acceptation sans ambiguïté).

## Conséquence d'une erreur et validation humaine prévue (obligatoire)
Une mauvaise spécification entraîne la génération d'un code inadéquat ; une validation humaine explicite (mode pas-à-pas) est proposée avant le passage à la phase d'architecture.

## Risques éthiques ou de confidentialité (obligatoire)
Risque d'injection de prompt malveillant dans la requête utilisateur ou de fuite de données sensibles si la description contient des clés ou informations privées.

## Approche écartée et pourquoi (facultatif)
Les règles métier pures ont été écartées car elles sont incapables d'interpréter la richesse sémantique des requêtes utilisateurs formulées librement en langage naturel.

