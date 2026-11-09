# Livrable 1 : Descriptif du projet mis à jour

**Projet n° 20 :** Agent multi-agents de développement logiciel  
**Cours :** Développement et déploiement d'applications intelligentes (Prof. A. Larhlimi)  
**Rédacteur :** Anas Mouqine (Membre A)  
**Relectrice :** Assia Nouaoury (Membre B)  
**Date :** 9 Novembre 2026  

---

### 1.1 Contexte et problème
Le développement d'une application logicielle complète (spécification fonctionnelle, modélisation de données, implémentation d'API, tests automatisés, interface et empaquetage) fait intervenir des compétences multiples et génère d'importantes frictions lors des passages de relais. Aujourd'hui, les ingénieurs réalisent ces étapes manuellement ou s'appuient sur des solutions opaques. Notre projet résout ce problème en développant un **système multi-agents autonome articulé autour de notre propre modèle de Machine Learning / NLP entraîné en local** : ce modèle classe les besoins utilisateurs, extrait les entités et prédit l'architecture adaptée, tandis qu'un orchestrateur séquentiel coordonne les agents avec boucle arrière de rétroaction et d'auto-guérison en cas d'échec des tests.

### 1.2 Objectif en une phrase
Entraîner notre propre modèle de Machine Learning pour guider un système multi-agents capable de concevoir, tester et empaqueter automatiquement une application logicielle complète à partir d'une simple requête textuelle, en suivant rigoureusement les 6 étapes d'ingénierie (*Cadrage ➔ Modèle ➔ API ➔ Tests ➔ Interface ➔ Paquet*).

### 1.3 Utilisateurs cibles et scénario d'usage principal
- **Utilisateurs cibles :** Élèves ingénieurs en informatique, développeurs et chefs de projet technique souhaitant générer des architectures logicielles vérifiables, reproductibles et locales.
- **Scénario d'usage principal :**
  1. L'utilisateur saisit sa demande logicielle (ex. : *« Créer une API de gestion des étudiants avec notes, filières et exports »* ou *« Créer un site web vitrine moderne pour une agence »*).
  2. L'**Agent Analyste** interroge notre **modèle de Machine Learning entraîné localement** pour classifier l'intention, déduire le domaine applicatif et structurer le cahier des charges fonctionnel.
  3. L'**Agent Architecte** utilise les prédictions du modèle pour générer le schéma relationnel, les schémas Pydantic et la liste ordonnée des routes API.
  4. L'**Agent Développeur** génère le code source de l'API REST FastAPI conforme à l'architecture prédite.
  5. L'**Agent Testeur** exécute la suite Pytest en bac à sable et l'**Agent Sécurité** audite le code contre les règles OWASP ; en cas d'erreur ou de vulnérabilité, le rapport est renvoyé au Développeur pour correction immédiate.
  6. L'**Agent UI** produit l'interface utilisateur interactive (Vanilla CSS/HTML5 et dashboard Streamlit).
  7. L'**Agent DevOps** génère la configuration d'empaquetage (`Dockerfile`, `docker-compose.yml`, README).
  8. L'utilisateur visualise la progression en direct et inspecte les livrables dans le Studio Web.

### 1.4 Fonctionnalités du MVP (Équipe de 2 étudiants)

| N° | Fonctionnalité | Ce que l'utilisateur voit ou obtient | Priorité |
| --- | --- | --- | --- |
| **F1** | Modèle IA propre et orchestration séquentielle | Inférence de notre propre modèle de Machine Learning (`models/software_model.joblib`) guidant les 6 agents pour produire des artefacts complets et cohérents. | Indispensable |
| **F2** | Boucle arrière de rétroaction et d'auto-guérison | Détection automatique des erreurs (traceback pytest ou audit de sécurité) et renvoi ciblé à l'Agent Développeur (plafond de sécurité à 3 itérations). | Indispensable |
| **F3** | Studio Web interactif et prévisualisation | Interface web moderne permettant de saisir les demandes, d'observer les prédictions du modèle, de suivre les agents et de tester l'application générée en direct. | Indispensable |

### 1.5 Services et composants techniques

| Service ou composant | Rôle dans le projet | Technologie choisie | Pourquoi ce choix |
| --- | --- | --- | --- |
| **Modèle IA Propre (ML / NLP)** | Classification d'intention, inférence du domaine logiciel et prédiction d'architecture | Pipeline Scikit-Learn (TF-IDF + Classifieur / Random Forest) entraîné sur nos données et sérialisé en `.joblib` | Modèle propre entraîné localement, 100 % reproductible, sans coût par requête ni dépendance à des APIs externes fermées. |
| **Mémoire partagée (Blackboard)** | Transmission fluide de l'état entre les 6 agents sans couplage fort | Dictionnaire typé `ProjectState` (Python `TypedDict`) | Ordre, lisibilité et sérialisation JSON directe sur disque. |
| **Outils appelés par l'agent** | Vérification syntaxique et exécution des tests | Analyseur statique Python `ast`, exécuteur `pytest`, audit regex OWASP | Garantit que le code produit fonctionne réellement avant livraison. |
| **API** | Exposition du modèle entraîné et des services d'orchestration | FastAPI + Pydantic v2 | Standard moderne du cours, documentation OpenAPI Swagger interactive. |
| **Interface** | Tableau de bord de pilotage et inspection des livrables | Vanilla CSS / HTML5 (sans Tailwind) + Streamlit | Respect strict de la règle "Readability and Order" et prévisualisation en direct. |
| **Conteneur et CI** | Empaquetage de l'application et intégration continue | Docker multi-stage, docker-compose, GitHub Actions | Environnement reproductible, testable par `pytest` à chaque push. |

### 1.6 Hors périmètre
- Dépendance à des APIs de LLM commerciales ou fermées (OpenAI, Gemini API, Claude API) : tout est opéré par notre propre modèle entraîné et notre logique d'agents locaux.
- Déploiement sur cluster Kubernetes managé en production multi-cloud (l'empaquetage Docker Compose suffit pour le MVP).
- Intégration d'une passerelle bancaire réelle (les paiements éventuels sont modélisés sous forme de simulations mockées).

### 1.7 Écart avec la fiche du catalogue
Nous avons aligné les rôles d'agents sur l'architecture standard du cours (*Du cadrage au paquet : TP1 à TP6*), en entraînant notre propre modèle de Machine Learning pour piloter les agents et en ajoutant un double mode d'interface : un Studio Web intégré avec prévisualisation en direct et un tableau de bord Streamlit.

### Critères d'acceptation (Vérifiés par la relectrice Assia Nouaoury)
- [x] Le problème et l'utilisateur sont compréhensibles sans le catalogue.
- [x] Le nombre de fonctionnalités (3) correspond à la taille de l'équipe (binôme).
- [x] Chaque fonctionnalité est démontrable (F1, F2, F3).
- [x] Chaque composant technique a une justification d'une ligne.
- [x] Le hors périmètre est rempli (exclusion explicite des APIs externes).
