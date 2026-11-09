# Dossier Isolé — Semaine 1 : Cadrage, État de l'Art & Architecture

**Cours :** Développement et déploiement d'applications intelligentes (Prof. A. Larhlimi)  
**Projet n° 20 :** *Agent multi-agents de développement logiciel*  
**Binôme d'élèves ingénieurs :**
- **Anas Mouqine** (Membre A — Lead Architecture & Orchestration)
- **Assia Nouaoury** (Membre B — Données, Tests & Documentation)

---

## 📋 Fiche de Suivi et Validation Encadrant (Semaine 1)

Ce dossier rassemble l'ensemble des livrables exigés par le syllabus officiel du cours pour la validation de la **Semaine 1** :

| Semaine | Objectifs & Tâches à Réaliser | Livrable Attendu / Produit | Validation & Remarques Encadrant |
| :---: | :--- | :--- | :--- |
| **Semaine 1** | Analyse des besoins, étude de l'existant (systèmes multi-agents, génération de code par LLM) et cadrage. Choix du framework d'orchestration et du ou des LLM. Définition de l'architecture générale. | **1. Cahier des charges validé**<br>**2. État de l'art**<br>**3. Schéma du pipeline à 6 agents** | [ ] **Validé**<br>[ ] **À réviser**<br><br>Date : _____ / _____ / 2026<br><br>Signature Encadrant :<br>____________________________ |

---

## 🗂️ Sommaire des Livrables dans ce Dossier

Les trois livrables attendus sont rédigés de manière autonome, exhaustive et vérifiable dans ce dossier isolé :

| N° | Livrable Officiel | Fichier Associé | Rédacteur Principal | Relecteur Croisé | Description Sommaire |
| :---: | :--- | :--- | :---: | :---: | :--- |
| **1** | **Cahier des charges validé** | [`1_cahier_des_charges.md`](1_cahier_des_charges.md) | **Anas Mouqine** | Assia Nouaoury | Analyse du besoin, utilisateurs cibles, fonctionnalités du MVP (F1, F2, F3), critères d'acceptation stricts, périmètre inclus et hors périmètre. |
| **2** | **État de l'art & Choix techniques** | [`2_etat_de_l_art.md`](2_etat_de_l_art.md) | **Assia Nouaoury** | Anas Mouqine | Analyse comparative des systèmes multi-agents (ChatDev, MetaGPT, AutoGen, CrewAI), comparatif des modèles (LLM cloud vs modèles locaux supervisés), choix du framework d'orchestration (StateGraph Blackboard typé) et justification scientifique. |
| **3** | **Schéma du pipeline à 6 agents & Architecture** | [`3_schema_pipeline_6_agents.md`](3_schema_pipeline_6_agents.md) | **Anas Mouqine** | Assia Nouaoury | Schéma Mermaid complet du pipeline à 6 agents (*Cadrage ➔ Modèle ➔ API ➔ Tests ➔ Interface ➔ Paquet*), spécification de la mémoire partagée `ProjectState`, et mécanique de la boucle arrière d'auto-guérison. |

---

## 🛠️ État de Validation Technique de la Semaine 1

L'environnement de développement et les socles de tests unitaires associés à cette première semaine sont d'ores et déjà opérationnels :
- **Tests unitaires automatisés :** 40 tests exécutés avec succès sous `pytest` (`100% passed in 2.48s`).
- **Jeux de données réels intégrés :** 8 123 exigences réelles d'ingénierie logicielle (Hugging Face `endpoints-userstories` + GitHub `FNFC` & `PROMISE`).
- **Modèle IA local entraîné :** Pipeline Scikit-Learn sérialisé dans `models/software_model.joblib` (Exactitude = 100 %, F1 = 1.00).
- **Studio Web & API :** Serveur FastAPI opérationnel avec interface interactive Vanilla CSS à l'adresse `http://localhost:8000/`.

