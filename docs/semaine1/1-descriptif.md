# Livrable 1 : Descriptif du projet mis à jour

**Projet n° 20 :** Studio de développement logiciel multi-agents Python & SQL relationnel (`multiagent-software`)  
**Cours :** Développement et déploiement d'applications intelligentes (Prof. A. Larhlimi)  
**Rédacteur :** Anas Mouqine (Membre A)  
**Relectrice :** Assia Nouaoury (Membre B)  
**Date :** Novembre 2026  

---

### 1.1 Contexte et problème
Le développement logiciel fiable et standardisé (spécification fonctionnelle, modélisation relationnelle rigoureuse, implémentation d'algorithmes et de services, tests unitaires aux limites, audit de sécurité et empaquetage) requiert une rigueur méthodique souvent compromise par les approches génératives généralistes non vérifiables. Aujourd'hui, les générateurs de code "boîte noire" produisent fréquemment du code halluciné, des schémas SQL dénormalisés sans contraintes d'intégrité, ou des failles de sécurité critiques (ex. injections SQL OWASP A03).

Notre projet résout ce problème en créant un **Studio d'Ingénierie Logicielle Multi-Agents spécialisé sur la triade Python standard, SQL relationnel (SQLite) et algorithmes**. Articulé autour de notre propre **modèle de Machine Learning / NLP entraîné localement** (Scikit-Learn TF-IDF + classifieurs multi-cibles), le système classifie les besoins, prédit la complexité algorithmique et structure l'architecture. Un orchestrateur séquentiel coordonne 6 agents spécialisés en respectant les 6 étapes d'ingénierie (*Cadrage ➔ Modèle ➔ Code/API ➔ Tests/Sécurité ➔ Interface/Studio ➔ Paquet*), avec une boucle arrière déterministe d'auto-guérison activée par l'exécution réelle de tests `pytest` et l'analyse statique de l'arbre syntaxique (Python `ast`).

### 1.2 Objectif en une phrase
Entraîner notre propre modèle de Machine Learning pour piloter un système multi-agents autonome capable de concevoir, modéliser en 3NF, implémenter en Python/SQL standard, tester rigoureusement et déployer dans un studio interactif des modules logiciels vérifiables couvrant la triade d'ingénierie (**Algorithmes computationnels**, **Schémas SQL relationnels 3NF**, et **Services CRUD FastAPI avec `sqlite3` standard**), avec boucle de rétroaction et d'auto-guérison sur échec.

### 1.3 Utilisateurs cibles et scénario d'usage principal
- **Utilisateurs cibles :** Étudiants en informatique, enseignants, développeurs backend et data engineers recherchant un studio local, pédagogique et déterministe de conception logicielle, conforme aux standards académiques (complexité $O(N)$, normalisation 3NF, TDD, sécurité OWASP).
- **Scénario d'usage principal couvrant la triade d'ingénierie :**
  1. **Saisie du besoin :** L'utilisateur formule une demande en langage naturel (français ou anglais) relevant de l'un des 3 piliers :
     - *Pilier 1 (Algorithmes) :* Ex. *« Implémenter un cache LRU O(1) avec structure ordonnée, gestion de capacité et politique d'éviction »* ou *« Algorithme de tri topologique pour ordonnancement de tâches avec détection de cycles »*.
     - *Pilier 2 (Schéma SQL & Analytique) :* Ex. *« Concevoir le schéma relationnel 3NF d'un système universitaire (étudiants, cours, inscriptions, prérequis) avec clés étrangères et requête analytique de moyenne pondérée »*.
     - *Pilier 3 (Service CRUD Python / SQLite) :* Ex. *« Développer une API FastAPI de gestion d'inventaire e-commerce avec persistance SQLite standard, requêtes SQL paramétrées et validation Pydantic v2 »*.
  2. **Cadrage intelligent (Agent Analyste) :** Le modèle ML local prédit l'archétype (`ALGO_COMPUTE`, `SQL_RELATIONAL`, `REST_API_CRUD`), la classe de complexité ($O(1), O(N), O(N \log N), O(N^2)$) et le domaine. L'agent génère le cahier des charges fonctionnel (`01_cadrage_spec.md`, `spec.json`).
  3. **Conception d'architecture (Agent Architecte) :** L'architecte formalise les contrats : schéma SQL DDL normalisé (`schema.sql` en 3NF avec contraintes `FOREIGN KEY` et `CHECK`), modèles Pydantic v2 et signatures de fonctions typées (`02_modele_arch.md`).
  4. **Implémentation logicielle (Agent Développeur) :** Génération du code source Python propre (PEP 8, typage strict) et des requêtes SQL paramétrées via la bibliothèque standard `sqlite3` (`?` placeholders, interdiction des f-strings).
  5. **Vérification en bac à sable (Agent Testeur & Sécurité) :** Exécution réelle de `pytest` (tests de cas limites : entrées nulles, listes vides, violations d'intégrité référentielle) et audit statique AST anti-injection SQL. Si une assertion échoue ou qu'une faille est détectée, le rapport d'erreur est renvoyé au Développeur pour correction immédiate (boucle arrière bornée à 3 itérations).
  6. **Studio Lab Interactif (Agent UI) :** Configuration du dashboard Streamlit interactif permettant de visualiser le graphe d'états, d'exécuter le code ou les requêtes SQL en mémoire vive (`:memory:`) et d'inspecter les métriques.
  7. **Empaquetage & DevOps (Agent DevOps) :** Production du conteneur Docker standardisé (`python:3.11-slim`), du fichier `docker-compose.yml`, des scripts de benchmarks et du guide d'exécution.
  8. **Exploitation :** L'utilisateur teste en direct son module dans le Studio Web, inspecte les logs d'auto-guérison et exporte les livrables générés.

### 1.4 Fonctionnalités du MVP (Équipe de 2 étudiants)

| N° | Fonctionnalité | Ce que l'utilisateur voit ou obtient | Priorité |
| --- | --- | --- | --- |
| **F1** | Modèle IA local & Orchestration de la Triade d'Ingénierie | Inférence de notre propre modèle ML (`models/software_model.joblib`) guidant les 6 agents pour générer des modules algorithmiques, des schémas SQL 3NF normalisés et des services FastAPI avec `sqlite3`. | Indispensable |
| **F2** | Boucle arrière déterministe de rétroaction et d'auto-guérison | Exécution en bac à sable réel de `pytest` et audit syntaxique AST (OWASP A03 injection SQL). En cas d'échec, renvoi automatique et ciblé à l'Agent Développeur avec correction du code (plafond strict à 3 itérations). | Indispensable |
| **F3** | Studio Lab interactif et bac à sable en mémoire | Dashboard Streamlit multi-onglets offrant la visualisation du pipeline, l'inspection DDL/code, l'exécution interactive en mémoire SQLite (`:memory:`) et l'affichage des badges de tests/sécurité. | Indispensable |

### 1.5 Services et composants techniques

| Service ou composant | Rôle dans le projet | Technologie choisie | Pourquoi ce choix |
| --- | --- | --- | --- |
| **Modèle IA Propre (ML / NLP)** | Inférence locale de l'archétype (`ALGO_COMPUTE`, `SQL_RELATIONAL`, `REST_API_CRUD`), de la complexité cible et des entités | Pipeline Scikit-Learn (TF-IDF enrichi + Classifieur) sérialisé en `models/software_model.joblib` | 100 % reproductible, exécutable hors-ligne, zéro coût par requête, indépendant des APIs de tiers. |
| **Mémoire partagée (Blackboard)** | Transmission fluide de l'état entre les 6 agents sans couplage fort | Dictionnaire typé `ProjectState` (`models/state.py`) | Lisibilité, typage statique, transparence des données et sérialisation JSON sur disque. |
| **Vérification & Bac à sable** | Exécution des suites de tests et audit de sécurité | Outils standard Python : exécuteur `pytest`, analyseur statique `ast`, bibliothèque `sqlite3` | Validation déterministe réelle (pas de simulation mockée) et détection des failles OWASP A03. |
| **Implémentation & Persistance** | Moteur algorithmique et services de données | Python 3.11 standard, `sqlite3` (requêtes paramétrées `?`), FastAPI + Pydantic v2 | Respect strict des standards de la bibliothèque standard Python et normalisation 3NF sans ORM lourd. |
| **Studio Lab & Interface** | Tableau de bord de pilotage, exécution live et inspection des livrables | Streamlit multi-onglets (`ui/app.py`) + Vanilla CSS / HTML5 | Conforme au principe "Readability and Order", prévisualisation immédiate et exécution SQLite `:memory:` en direct. |
| **Conteneur & Packaging** | Empaquetage standardisé et reproductible de la solution | Docker (`python:3.11-slim`), docker-compose, scripts de benchmarks | Isolation complète, portabilité immédiate et validation automatisée en environnement propre. |

### 1.6 Hors périmètre
- Dépendance à des APIs de LLM commerciales ou fermées (OpenAI GPT, Google Gemini, Anthropic Claude) dans le pipeline de base : tout repose sur notre modèle ML local et la logique déterministe de nos agents.
- ORM lourds (SQLAlchemy complexe, Tortoise, Django ORM) : priorité accordée à SQLite et SQL Vanilla paramétré (`sqlite3`) pour garantir la transparence pédagogique, la normalisation 3NF explicite et la vérifiabilité statique AST.
- Déploiement sur cluster Kubernetes managé en production multi-cloud (l'empaquetage Docker Compose et script local répondent au MVP).
- Saisie manuelle de code dans la boucle : l'auto-guérison entre le Testeur et le Développeur est 100 % autonome jusqu'au plafond de 3 itérations.

### 1.7 Écart avec la fiche du catalogue
Nous avons fait évoluer le sujet initial d'un générateur web générique "tout-venant" vers un **Studio d'Ingénierie Logicielle Python & SQL Relationnel**, hautement valorisable académiquement. Cette spécialisation ancre le projet dans les concepts fondamentaux de l'informatique (structures de données, complexité temporelle/spatiale, forme normale 3NF, mitigation des failles OWASP) tout en conservant scrupuleusement le cycle de vie en 6 étapes du cours (*Du cadrage au paquet : TP1 à TP6*), notre modèle ML local propre et un Studio Lab Streamlit pour la démonstration interactive en direct.

### Critères d'acceptation (Vérifiés par la relectrice Assia Nouaoury)
- [x] Le problème, la triade d'ingénierie et l'utilisateur cible sont parfaitement compréhensibles sans le catalogue.
- [x] Le nombre de fonctionnalités (3) correspond à la taille de l'équipe (binôme).
- [x] Chaque fonctionnalité (F1, F2, F3) est démontrable de manière déterministe.
- [x] Chaque composant technique a une justification claire, alignée sur Python standard et SQLite.
- [x] Le hors périmètre explicite le refus des APIs LLM externes et des ORM lourds.
- [x] La boucle arrière d'auto-guérison est bornée (max 3 itérations) et vérifiable par tests réels.
