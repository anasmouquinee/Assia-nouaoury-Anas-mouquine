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
| **Nom et source** | Banque de requêtes et spécifications d'ingénierie logicielle (`data/sample/software_prompts.json`) |
| **Producteur ou propriétaire** | Binôme Anas Mouqine & Assia Nouaoury, inspiré des sujets types d'ingénierie logicielle |
| **Volume** | 25 cas de demandes logicielles complètes (dont 5 cas majeurs échantillonnés dans le dépôt Git) |
| **Format et structure** | JSON structuré : `id`, `title`, `domain`, `prompt`, `expected_entities`, `expected_endpoints` |
| **Langue et période** | Français et Anglais, Novembre 2026 |
| **Licence et droits d'usage** | Licence MIT / Open Academic License (usage pédagogique libre) |
| **Données personnelles ou sensibles** | Aucune (données d'ingénierie logicielle et cas d'usage fictifs) |
| **Emplacement des données complètes** | Directement dans le dépôt : `data/sample/software_prompts.json` et `data/sample_requests.json` |

### 2.2 Qualité constatée sur l'échantillon
L'échantillon comporte des requêtes claires réparties sur 4 domaines (universitaire, web d'entreprise, e-commerce, facility management). Les données sont exemptes de doublons et validées par un schéma JSON strict.

```json
{
  "id": "CASE-01",
  "title": "Système de Gestion Universitaire",
  "domain": "Éducation",
  "prompt": "Développer une application pour gérer les étudiants, filières et notes avec calcul de moyennes et export des résultats.",
  "expected_entities": ["Student", "Course", "Grade"],
  "expected_endpoints": ["GET /students", "POST /students", "POST /grades", "GET /students/{id}/report"]
}
```

### 2.3 Justification

| Fonctionnalité | Données utilisées | En quoi elles suffisent |
| --- | --- | --- |
| **F1 (Orchestration)** | Prompts textuels variés (`prompt`, `domain`) | Permettent de tester la capacité des agents à extraire des besoins et concevoir des architectures sur plusieurs métiers. |
| **F2 (Rétroaction)** | Critères attendus (`expected_endpoints`, `expected_entities`) | Servent d'oracles de test pour injecter des anomalies volontaires et vérifier que la boucle arrière se déclenche et s'arrête. |
| **F3 (Interface)** | Titres et descriptions des cas d'exemples | Alimentent les boutons d'exemples rapides du Studio Web pour permettre une démonstration en un clic lors de la soutenance. |

### 2.4 Alternative de repli
En cas de besoin de requêtes supplémentaires plus complexes, nous utiliserons le jeu de données public d'ingénierie logicielle **SWE-bench / HumanEval** (licence permissive). Ce que nous perdons : la formulation en français, mais nous gagnons un volume plus important d'énoncés.

### 2.5 Jeu de test
Un jeu de test de **20 cas d'évaluation** rédigé par Assia Nouaoury couvrant :
- 8 cas d'APIs REST standards (CRUD avec base de données)
- 6 cas de sites web vitrines et interfaces interactives
- 6 cas limites ou délibérément incomplets pour tester la robustesse de l'Agent Analyste et le déclenchement de la rétroaction.

### Critères d'acceptation (Vérifiés par le relecteur Anas Mouqine)
- [x] L'échantillon est dans `data/sample/software_prompts.json` et s'ouvre sans erreur.
- [x] La licence autorise l'usage dans un projet de cours.
- [x] Aucune donnée personnelle réelle présente.
- [x] Chaque fonctionnalité du MVP est couverte par la justification.
- [x] L'alternative de repli est accessible.
- [x] Le jeu de test (20 cas) est défini.
