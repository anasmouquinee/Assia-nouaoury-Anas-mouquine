# Livrable 2 : Dataset

**Projet n° 20 :** Agent multi-agents de développement logiciel  
**Cours :** Développement et déploiement d'applications intelligentes (Prof. A. Larhlimi)  
**Rédactrice :** Assia Nouaoury (Membre B)  
**Relecteur :** Anas Mouqine (Membre A)  
**Date :** 9 Novembre 2026  
**Fichiers associés :** `data/sample/software_prompts.json` & `data/sample_requests.json`

---

### 2.1 Description

| Rubrique | Réponse |
| --- | --- |
| **Nom et source** | Banque de données étiquetées d'ingénierie logicielle (`data/sample/software_prompts.json` et `data/dataset.json`) |
| **Producteur ou propriétaire** | Binôme Anas Mouqine & Assia Nouaoury, inspiré des spécifications réelles d'ingénierie logicielle |
| **Volume** | 25 cas étiquetés d'ingénierie logicielle complète (dont 5 cas majeurs échantillonnés dans le dépôt Git) |
| **Format et structure** | JSON et CSV structurés : `id`, `prompt`, `domain`, `task_type`, `expected_entities`, `expected_endpoints`, `architecture_pattern` |
| **Langue et période** | Français et Anglais, Novembre 2026 |
| **Licence et droits d'usage** | Licence MIT / Open Academic License (usage pédagogique libre) |
| **Données personnelles ou sensibles** | Aucune (données d'ingénierie logicielle et cas d'usage fictifs) |
| **Emplacement des données complètes** | Directement dans le dépôt : `data/sample/software_prompts.json` et `data/sample_requests.json` |

### 2.2 Qualité constatée sur l'échantillon
L'échantillon comporte des requêtes claires et équilibrées réparties sur plusieurs domaines (universitaire, gestion web, e-commerce, services). Chaque enregistrement dispose d'étiquettes de vérité terrain précises (classes de domaine, entités obligatoires, schémas attendus) prêtes pour l'entraînement supervisé de notre classifieur Scikit-Learn.

```json
{
  "id": "CASE-01",
  "title": "Système de Gestion Universitaire",
  "domain": "Éducation",
  "task_type": "REST_API_CRUD",
  "prompt": "Développer une application pour gérer les étudiants, filières et notes avec calcul de moyennes et export des résultats.",
  "expected_entities": ["Student", "Course", "Grade"],
  "expected_endpoints": ["GET /students", "POST /students", "POST /grades", "GET /students/{id}/report"],
  "architecture_pattern": "FastAPI_Pydantic_SQLite"
}
```

### 2.3 Justification

| Fonctionnalité | Données utilisées | En quoi elles suffisent |
| --- | --- | --- |
| **F1 (Modèle propre & Orchestration)** | Requêtes textuelles (`prompt`) et étiquettes cibles (`domain`, `task_type`, `expected_entities`) | Servent à entraîner (`fit`) notre pipeline Scikit-Learn (TF-IDF + classifieur) pour prédire l'intention et guider les agents sans API externe. |
| **F2 (Rétroaction)** | Critères attendus (`expected_endpoints`, `expected_entities`) | Servent d'oracles de test pour injecter des anomalies volontaires et vérifier que la boucle arrière se déclenche et s'arrête. |
| **F3 (Interface)** | Titres, domaines et prompts d'exemples | Alimentent les boutons de test rapide du Studio Web pour permettre une démonstration en un clic lors de la soutenance. |

### 2.4 Alternative de repli
En cas de besoin de données supplémentaires pour enrichir notre modèle, nous utiliserons le jeu de données public d'ingénierie logicielle **Software Requirements / GitHub Issues Dataset** (licence permissive). Ce que nous perdons : la spécificité des templates français du cours, mais nous gagnons un volume étendu pour optimiser la généralisation du modèle.

### 2.5 Jeu de test
Un jeu de test de **20 cas d'évaluation** préparé par Assia Nouaoury couvrant :
- 8 cas d'APIs REST standards (CRUD avec base de données)
- 6 cas de sites web vitrines et interfaces interactives
- 6 cas limites ou ambigus pour tester la robustesse de prédiction de notre modèle IA et le déclenchement de la rétroaction.

### Critères d'acceptation (Vérifiés par le relecteur Anas Mouqine)
- [x] L'échantillon étiqueté est dans `data/sample/software_prompts.json` et s'ouvre sans erreur.
- [x] La licence autorise l'usage dans un projet de cours.
- [x] Aucune donnée personnelle réelle présente.
- [x] Chaque fonctionnalité du MVP est couverte par la justification de l'entraînement et des tests.
- [x] L'alternative de repli est accessible.
- [x] Le jeu de test (20 cas) est défini.
