# Livrable 1 : Cahier des Charges Validé (Semaine 1)

**Cours :** Développement et déploiement d'applications intelligentes (Prof. A. Larhlimi)  
**Projet n° 20 :** *Agent multi-agents de développement logiciel*  
**Rédacteur :** Anas Mouqine (Membre A)  
**Relectrice :** Assia Nouaoury (Membre B)  
**Statut :** Soumis à validation encadrant  

---

## 1. Contexte et Problématique

Le développement d'une application logicielle moderne suit un cycle d'ingénierie rigoureux et séquentiel composé de six étapes fondamentales :
1. **Cadrage & Spécification fonctionnelle** (User stories, critères d'acceptation, périmètre)
2. **Modélisation technique** (Schémas relationnels, entités typées, contrats d'interface)
3. **Implémentation logicielle** (Code source de l'API REST, logique métier, contrôleurs)
4. **Validation & Assurance qualité** (Tests unitaires, tests d'intégration, audit de sécurité OWASP)
5. **Interface utilisateur** (Tableau de bord, vitrine sémantique, interaction dynamique)
6. **Empaquetage & Déploiement** (Conteneurisation Docker, orchestration, intégration continue)

Dans la pratique industrielle actuelle, ce cycle génère d'importantes frictions lors du passage de relais entre profils hétérogènes (analyste ➔ architecte ➔ développeur ➔ testeur ➔ intégrateur). Les tentatives d'automatisation via des modèles génératifs monolithiques souffrent d'écueils majeurs : absence de validation intermédiaire, hallucinations syntaxiques, incapacité d'auto-évaluation et manque de séparation des responsabilités.

**Notre solution :** Un **système multi-agents autonome**, articulé autour d'une mémoire partagée structurée (Blackboard Pattern) et guidé par notre propre modèle d'apprentissage supervisé, capable de mener à bien ces 6 étapes avec une boucle arrière automatique de rétroaction (auto-guérison) en cas d'erreur de test ou de faille de sécurité.

---

## 2. Objectif Principal

> **Concevoir, tester et empaqueter automatiquement une application logicielle complète, fonctionnelle et vérifiable à partir d'une simple requête textuelle en langage naturel, en suivant rigoureusement les 6 étapes canoniques d'ingénierie logicielle (*Cadrage ➔ Modèle ➔ API ➔ Tests ➔ Interface ➔ Paquet*).**

---

## 3. Utilisateurs Cibles et Scénario d'Usage

### 3.1 Utilisateurs Cibles
- **Élèves ingénieurs et enseignants :** Support pédagogique pour prototyper, comprendre et valider les bonnes pratiques de génie logiciel et d'architecture propre.
- **Développeurs de logiciels :** Accélération de la phase d'initialisation de projets (scaffolding intelligent, génération des schémas Pydantic et des suites de tests associées).
- **Chefs de projets techniques :** Transformation rapide d'un besoin fonctionnel brut en un dossier complet d'artefacts exécutables.

### 3.2 Scénario d'Usage Nominal
1. L'utilisateur saisit son idée logicielle dans le Studio Web (ex. : *« Créer une application de gestion de clinique vétérinaire pour animaux, consultations et vaccins »* ou *« Créer une API de gestion de bibliothèque avec livres et emprunts »*).
2. L'**Agent Analyste** analyse la demande, extrait les entités métier clés via le moteur NLP, et génère le cahier des charges fonctionnel (`01_cadrage_spec.md`).
3. L'**Agent Architecte** conçoit le schéma relationnel de données, les modèles typés Pydantic et la liste ordonnée des routes d'API (`modele_arch.json`).
4. L'**Agent Développeur** écrit le code source complet du serveur web et de l'API REST FastAPI (`main.py`).
5. L'**Agent Testeur & Sécurité** exécute la suite de tests unitaires `pytest` en bac à sable et audite le code contre les règles OWASP. Si un test échoue ou si une anomalie est détectée, le rapport d'erreur est immédiatement renvoyé à l'Agent Développeur pour correction automatique (boucle arrière plafonnée à 3 itérations).
6. L'**Agent UI** conçoit l'interface utilisateur interactive (Vanilla CSS/HTML5 et dashboard Streamlit).
7. L'**Agent DevOps** génère les configurations de conteneurisation (`Dockerfile`, `docker-compose.yml`, README).
8. L'utilisateur visualise la progression en direct sur le Studio Web, consulte les artefacts et interagit avec le site ou l'API dans l'iframe intégrée.

---

## 4. Fonctionnalités Détaillées du MVP (Équipe de 2 étudiants)

| N° | Fonctionnalité | Description Détaillée | Ce que l'utilisateur obtient | Priorité |
| :---: | :--- | :--- | :--- | :---: |
| **F1** | **Orchestration multi-agents séquentielle & extraction adaptative** | Enchaînement déterministe des 6 agents spécialisés via une mémoire partagée typée (`ProjectState`), avec extraction sémantique des entités propres à chaque domaine (Santé, Culture, Université, Hôtellerie, Commerce, etc.). | Un dossier d'artefacts complets, syntaxiquement valides et immédiatement opérationnels. | **Indispensable** |
| **F2** | **Boucle arrière de rétroaction et d'auto-guérison** | Détection automatique des erreurs (traceback d'échec pytest ou vulnérabilité OWASP) et transmission ciblée à l'Agent Développeur avec correction du code (plafond de sécurité à 3 itérations). | Garantie d'un code livré avec un taux de réussite aux tests de 100 % et zéro faille critique. | **Indispensable** |
| **F3** | **Studio Web interactif et prévisualisation live** | Interface utilisateur moderne en pur Vanilla CSS (variables `:root`, mode sombre/clair, sans Tailwind) permettant de lancer la génération, de suivre les badges d'avancement des agents et de manipuler l'application générée dans une iframe. | Expérience utilisateur fluide en local, démonstration en 1 clic lors de la soutenance. | **Indispensable** |

---

## 5. Composants et Choix Techniques

| Composant | Rôle dans l'Architecture | Technologie Retenue | Justification Technique |
| :--- | :--- | :--- | :--- |
| **Modèle IA Propre (NLP & Classification)** | Analyse de prompt, extraction d'entités métier et classification d'intention | Pipeline Scikit-Learn (`TfidfVectorizer` + `LogisticRegression(class_weight='balanced')`) | Entraîné localement sur 8 000+ données réelles, 100 % autonome, temps d'inférence < 5 ms, zéro dépendance API payante. |
| **Mémoire Partagée (Blackboard)** | Transmission des artefacts entre les agents sans couplage fort | Dictionnaire typé `ProjectState` (Python `TypedDict`) | Ordre, traçabilité rigoureuse, sérialisation JSON directe sur disque et conformité aux règles SOLID. |
| **Outils de Vérification** | Contrôle syntaxique, bac à sable de tests et audit sécurité | Analyseur statique `ast`, runner `pytest`, analyseur regex OWASP | Garantit que le code produit fonctionne réellement et est exempt de failles d'injection. |
| **Serveur Backend & API** | Exposition des services d'orchestration et consultation d'artefacts | FastAPI + Pydantic v2 | Standard moderne du cours, typage strict, documentation Swagger OpenAPI interactive. |
| **Interface Utilisateur** | Studio de pilotage et prévisualisation live | HTML5 sémantique + pur Vanilla CSS (variables `:root`) + JS | Respect strict de la règle "Readability and Order > Speed", responsive mobile-first, zéro dépendance externe. |
| **Empaquetage & CI** | Conteneurisation reproductible et pipeline d'intégration | Docker multi-stage, docker-compose, GitHub Actions | Environnement reproductible, validation automatique par `pytest` à chaque commit. |

---

## 6. Périmètre Inclus et Hors Périmètre

### 6.1 Périmètre Inclus (Ce qui est réalisé)
- Traitement de requêtes en langage naturel variées (domaines arbitraires : éducation, bibliothèques, vétérinaire, hôtellerie, agence web, etc.).
- Extraction dynamique des entités et génération de classes Pydantic avec typage fort et validateurs de données.
- Génération d'endpoints REST FastAPI complets (CRUD avec pagination, filtres et gestion centralisée des erreurs HTTP 200, 201, 404, 422).
- Génération et exécution de la suite de tests automatisés `pytest` et de l'audit de sécurité OWASP.
- Boucle de rétroaction et d'auto-correction automatique (jusqu'à 3 itérations).
- Double interface : Studio Web interactif (FastAPI + Vanilla CSS) et tableau de bord Streamlit.
- Empaquetage Docker multi-stage et fichier `docker-compose.yml`.

### 6.2 Hors Périmètre (Ce qui est exclu du MVP)
- **APIs fermées de LLM cloud payantes (OpenAI, Gemini API, Claude) :** Le projet fonctionne en autonomie locale complète grâce à notre modèle supervisé propre.
- **Déploiement sur cluster Kubernetes managé en production cloud :** L'empaquetage Docker Compose suffit pour le périmètre du projet académique.
- **Passerelle de paiement bancaire réelle :** Les transactions éventuelles sont simulées sous forme de services mockés.
- **Multi-langages de programmation :** La génération se concentre sur la pile officielle du cours (Python 3.11+, FastAPI, Vanilla CSS/HTML5, JS).

---

## 7. Critères d'Acceptation et Traçabilité

- [x] **Compréhension autonome :** Le problème, le contexte et la valeur ajoutée sont explicites et lisibles.
- [x] **Adéquation équipe-projet :** Les 3 fonctionnalités du MVP sont strictement calibrées pour un binôme sur 4 semaines.
- [x] **Démontrabilité :** Chaque fonctionnalité F1, F2, F3 dispose d'une procédure de démonstration vérifiable.
- [x] **Règle de style respectée :** L'interface n'utilise aucun framework CSS externe (Tailwind/Bootstrap) et repose exclusivement sur des variables `:root` Vanilla CSS.
- [x] **Zéro dépendance LLM payante :** Le modèle IA fonctionne 100 % en local sur le jeu de données d'entraînement.

