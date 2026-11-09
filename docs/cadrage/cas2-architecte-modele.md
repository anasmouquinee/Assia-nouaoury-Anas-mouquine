# Fiche de cadrage : Agent Architecte et Conception du Modèle

> Remplir chaque rubrique en une à trois phrases. Les rubriques marquées (obligatoire) sont vérifiées par `pytest`.

## Besoin en une phrase (obligatoire)
Concevoir l'architecture technique, le schéma relationnel de données et les contrats d'API à partir du cahier des charges fonctionnel.

## Utilisateur final (obligatoire)
L'Agent Développeur qui consomme ces contrats techniques, ainsi que l'ingénieur logiciel supervisant la structure de l'application.

## Approche retenue (obligatoire)

Cocher une seule case :

- [ ] Règles métier
- [ ] Machine learning
- [x] RAG
- [ ] Modèle génératif seul

## Justification (obligatoire, citer au moins deux critères de la grille : (a) données étiquetées, (b) vérifiabilité, (c) coût par requête, (d) conséquence d'une erreur)
Une approche RAG permet d'ancrer la conception sur des patrons d'architecture officiels et des bonnes pratiques SOLID documentées, réduisant le risque de (d) conséquence d'une erreur structurelle majeure. De plus, la (b) vérifiabilité est forte car les contrats Pydantic générés sont validés syntaxiquement par analyseur statique (AST) dès leur création.

## Données nécessaires et leur origine (obligatoire)
Le fichier de spécification issu du cadrage (SPEC.md) combiné à une base de connaissances interne sur les patrons d'architecture (Clean Architecture, REST, SQLAlchemy).

## Métrique de succès et seuil d'acceptation (obligatoire)
Validité syntaxique et cohérence relationnelle à 100 % (absence de clés étrangères orphelines et validation Pydantic sans erreur).

## Conséquence d'une erreur et validation humaine prévue (obligatoire)
Une erreur sur le modèle de données bloque l'implémentation de l'API ; le système permet à l'utilisateur d'inspecter et modifier les schémas avant l'étape de codage.

## Risques éthiques ou de confidentialité (obligatoire)
Conception accidentelle de schémas stockant des mots de passe en clair ou exposant des données personnelles sans chiffrement adéquat.

## Approche écartée et pourquoi (facultatif)
Le modèle génératif seul sans documentation de référence a été écarté pour éviter les hallucinations sur les versions de bibliothèques et les syntaxes obsolètes.

