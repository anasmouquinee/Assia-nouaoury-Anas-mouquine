# Livrable 1 : Descriptif du projet mis à jour

**Projet n° 20 :** Agent multi-agents de développement logiciel  
**Cours :** Développement et déploiement d'applications intelligentes (Prof. A. Larhlimi)  
**Rédacteur :** Anas Mouqine (Membre A)  
**Relectrice :** Assia Nouaoury (Membre B)  
**Date :** 9 Novembre 2026  

---

### 1.1 Contexte et problème
Le développement d'une application logicielle complète (spécification, conception du modèle, implémentation de l'API, tests, interface et empaquetage) fait intervenir des compétences multiples et génère d'importantes frictions lors des passages de relais. Aujourd'hui, les ingénieurs réalisent ces étapes manuellement ou s'appuient sur des modèles génératifs monolithiques incapables d'auto-évaluation et sans séparation des responsabilités. Notre système multi-agents résout ce problème en confiant chaque étape à un agent spécialisé sous la supervision d'un orchestrateur doté d'une boucle arrière de rétroaction automatique en cas d'erreur.

### 1.2 Objectif en une phrase
Concevoir, tester et empaqueter automatiquement une application logicielle complète et opérationnelle à partir d'une simple requête textuelle, en suivant rigoureusement les 6 étapes d'ingénierie (*Cadrage ➔ Modèle ➔ API ➔ Tests ➔ Interface ➔ Paquet*).

### 1.3 Utilisateurs cibles et scénario d'usage principal
- **Utilisateurs cibles :** Élèves ingénieurs en informatique, développeurs de logiciels et chefs de projet technique souhaitant prototyper ou industrialiser rapidement des architectures logicielles complètes.
- **Scénario d'usage principal :**
  1. L'utilisateur saisit sa demande (ex. : *« Créer une API de gestion des étudiants avec notes, filières et exports »* ou *« Créer un site web vitrine moderne pour une agence »*).
  2. L'**Agent Analyste** produit la fiche de cadrage fonctionnel, les user stories et les critères d'acceptation.
  3. L'**Agent Architecte** conçoit le modèle de données, les schémas Pydantic et la liste ordonnée des endpoints.
  4. L'**Agent Développeur** écrit le code source de l'API et du serveur web FastAPI.
  5. L'**Agent Testeur** génère et exécute la suite Pytest, tandis que l'**Agent Sécurité** effectue l'audit statique OWASP ; en cas d'anomalie, le travail est renvoyé au Développeur pour correction immédiate.
  6. L'**Agent UI** conçoit l'interface utilisateur interactive (client Streamlit et/ou site web HTML5/Vanilla CSS).
  7. L'**Agent DevOps** génère la configuration d'empaquetage (`Dockerfile`, `docker-compose.yml`, README).
  8. L'utilisateur visualise le pipeline en direct et récupère le dossier d'artefacts prêt à l'emploi.

### 1.4 Fonctionnalités du MVP (Équipe de 2 étudiants)

| N° | Fonctionnalité | Ce que l'utilisateur voit ou obtient | Priorité |
| --- | --- | --- | --- |
| **F1** | Orchestration multi-agents séquentielle | Exécution fluide des 6 étapes (Cadrage ➔ Modèle ➔ API ➔ Tests ➔ Interface ➔ Paquet) avec production d'artefacts conformes aux spécifications. | Indispensable |
| **F2** | Boucle arrière de rétroaction et d'auto-guérison | Renvoi automatique du rapport d'erreurs (traceback pytest ou faille de sécurité) au Développeur avec correction du code (plafond à 3 itérations). | Indispensable |
| **F3** | Studio Web interactif et prévisualisation | Interface web moderne permettant de saisir les demandes, d'observer la progression des agents et de prévisualiser le site web ou l'API générée. | Indispensable |

### 1.5 Services et composants techniques

| Service ou composant | Rôle dans le projet | Technologie choisie | Pourquoi ce choix |
| --- | --- | --- | --- |
| **Modèles (LLM)** | Génération sémantique des spécifications, modèles et code source | API Gemini / Claude / OpenAI (avec mode heuristique local) | Flexibilité pour s'adapter à tout domaine logiciel tout en restant vérifiable. |
| **Mémoire partagée (Blackboard)** | Transmission de l'état entre les 6 agents sans couplage fort | Dictionnaire typé `ProjectState` (Python `TypedDict`) | Ordre, lisibilité et sérialisation JSON immédiate sur disque. |
| **Outils appelés par l'agent** | Vérification syntaxique et exécution des tests | Analyseur statique Python `ast`, exécuteur `pytest`, audit regex OWASP | Garantit que le code produit fonctionne réellement avant livraison. |
| **API** | Exposition des services d'orchestration et consultation d'artefacts | FastAPI + Pydantic v2 | Standard moderne du cours, documentation OpenAPI interactive automatique. |
| **Interface** | Tableau de bord de pilotage et inspection des livrables | Vanilla CSS / HTML5 (sans Tailwind) + Streamlit | Respect strict de la règle "Readability and Order" et prévisualisation en direct. |
| **Conteneur et CI** | Empaquetage de l'usine logicielle et intégration continue | Docker multi-stage, docker-compose, GitHub Actions | Environnement reproductible, testable par `pytest` à chaque push. |

### 1.6 Hors périmètre
- Déploiement sur cluster Kubernetes managé en production multi-cloud (l'empaquetage Docker Compose suffit pour le MVP).
- Intégration d'une passerelle bancaire réelle (les paiements éventuels sont modélisés sous forme de simulations mockées).
- Génération de code dans des langages non maîtrisés (le système se concentre sur Python, FastAPI, HTML/CSS/JS).

### 1.7 Écart avec la fiche du catalogue
Nous avons aligné les rôles d'agents sur l'architecture standard du cours (*Du cadrage au paquet : TP1 à TP6*), en ajoutant un double mode d'interface : un Studio Web intégré avec prévisualisation en direct et un tableau de bord Streamlit.

### Critères d'acceptation (Vérifiés par la relectrice Assia Nouaoury)
- [x] Le problème et l'utilisateur sont compréhensibles sans le catalogue.
- [x] Le nombre de fonctionnalités (3) correspond à la taille de l'équipe (binôme).
- [x] Chaque fonctionnalité est démontrable (F1, F2, F3).
- [x] Chaque composant technique a une justification d'une ligne.
- [x] Le hors périmètre est rempli.
