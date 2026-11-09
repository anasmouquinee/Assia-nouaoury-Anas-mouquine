# Fiche de cadrage : Orchestration Multi-Agents et Rétroaction

> Remplir chaque rubrique en une à trois phrases. Les rubriques marquées (obligatoire) sont vérifiées par `pytest`.

## Besoin en une phrase (obligatoire)
Orchestrer le cycle de vie logiciel de bout en bout et renvoyer le travail en arrière en cas d'échec des tests ou d'alerte sécurité.

## Utilisateur final (obligatoire)
L'ensemble des agents spécialisés de la chaîne ainsi que l'utilisateur qui suit le déroulement de la génération en temps réel.

## Approche retenue (obligatoire)

Cocher une seule case :

- [x] Règles métier
- [ ] Machine learning
- [ ] RAG
- [ ] Modèle génératif seul

## Justification (obligatoire, citer au moins deux critères de la grille : (a) données étiquetées, (b) vérifiabilité, (c) coût par requête, (d) conséquence d'une erreur)
Le contrôle du flux d'exécution et les conditions de rétroaction doivent reposer sur des règles métier déterministes (code retour de pytest, seuils de couverture) assurant une totale (b) vérifiabilité mathématique. Cette approche évite tout surcoût de (c) coût par requête d'un LLM pour de la pure logique d'état et garantit la terminaison de la boucle (plafond à 3 itérations).

## Données nécessaires et leur origine (obligatoire)
État partagé du graphe (Blackboard ProjectState) enrichi à chaque étape par les rapports d'exécution de pytest, les audits de sécurité et les artefacts de code.

## Métrique de succès et seuil d'acceptation (obligatoire)
Taux de réussite des cycles de correction automatique supérieur à 80 % en moins de 3 itérations de rétroaction, sans boucle infinie.

## Conséquence d'une erreur et validation humaine prévue (obligatoire)
Une défaillance de l'orchestrateur risquerait d'entraîner une boucle infinie coûteuse ; un arrêt d'urgence plafonné à 3 itérations bascule automatiquement le contrôle vers l'humain.

## Risques éthiques ou de confidentialité (obligatoire)
Exécution de code non sécurisé dans l'environnement hôte ; un bac à sable (sandbox) isolé est impératif pour exécuter les tests du développeur en toute sécurité.

## Approche écartée et pourquoi (facultatif)
Un orchestrateur piloté par LLM non contraint a été écarté car il introduit de l'indéterminisme dans le routage d'erreurs et des risques de boucles infinies non maîtrisées.

