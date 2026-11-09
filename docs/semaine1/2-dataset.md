# Livrable 2 : Dataset

**Projet n° 20 :** Agent multi-agents de développement logiciel  
**Cours :** Développement et déploiement d'applications intelligentes (Prof. A. Larhlimi)  
**Rédactrice :** Assia Nouaoury (Membre B)  
**Relecteur :** Anas Mouqine (Membre A)  
**Date :** 9 Novembre 2026  
**Fichiers associés :** `data/sample/software_prompts.json`, `data/external/endpoints_userstories.csv`, `data/external/fnfc_requirements.csv`, `data/external/promise_requirements.csv`

---

### 2.1 Description

| Rubrique | Réponse |
| --- | --- |
| **Nom et source** | Corpus multi-sources d'ingénierie logicielle :<br>1. **Hugging Face** (`Gabrielkdc/endpoints-userstories`) : associations User Stories ➔ Endpoints REST.<br>2. **GitHub** (`FNFC & PROMISE Software Requirements Classification`) : exigences logicielles étiquetées (Fonctionnel, Sécurité OWASP, Performance, UI).<br>3. **Dépôt local** : `data/sample/software_prompts.json` (spécifications complètes multi-métiers). |
| **Producteur ou propriétaire** | Communauté open-source (Hugging Face / GitHub / Kaggle) et curation par le binôme Anas Mouqine & Assia Nouaoury |
| **Volume** | **8 123 enregistrements réels** :<br>• 7 060 exigences logicielles (FNFC)<br>• 969 exigences industrielles (PROMISE)<br>• 94 user stories associées à des méthodes et routes HTTP (Hugging Face)<br>• 50+ applications complètes multi-domaines avec entités et schémas |
| **Format et structure** | CSV et JSON structurés : `prompt`, `domain`, `task_type`, `expected_entities`, `expected_endpoints`, `security_class`, `HTTP Method`, `Endpoint` |
| **Langue et période** | Bilingue Français & Anglais, corpus consolidé en Novembre 2026 |
| **Licence et droits d'usage** | Licence MIT / Open Academic License (usage pédagogique et recherche libre) |
| **Données personnelles ou sensibles** | Aucune (cas d'ingénierie logicielle et exigences anonymisées) |
| **Emplacement des données complètes** | Dans le dépôt : `data/external/` et `data/sample/software_prompts.json` |

### 2.2 Qualité constatée sur l'échantillon
Le corpus combine la richesse du langage naturel réel (plus de 8 000 exigences issues de projets logiciels concrets) avec un étiquetage strict par classe : exigences fonctionnelles (`F`), sécurité (`SE`), performance (`PE`) et look-and-feel (`LF`). Les user stories issues de Hugging Face associent directement le besoin utilisateur à des signatures d'API concrètes (`GET /users`, `POST /records`).

```json
{
  "id": "CASE-01",
  "title": "Système de Gestion Universitaire",
  "domain": "Éducation",
  "task_type": "REST_API_CRUD",
  "prompt": "Développer une application pour gérer les étudiants, filières et notes avec calcul de moyennes et export des résultats.",
  "expected_entities": ["Etudiant", "Filiere", "Note", "Semestre"],
  "expected_endpoints": ["POST /api/v1/etudiants", "GET /api/v1/etudiants", "GET /api/v1/etudiants/{id}"],
  "architecture_pattern": "FastAPI_Pydantic_SQLite"
}
```

### 2.3 Justification

| Fonctionnalité | Données utilisées | En quoi elles suffisent |
| --- | --- | --- |
| **F1 (Modèle propre & Orchestration)** | Corpus de 8 000+ exigences (FNFC + UserStories Hugging Face + Prompts bilingues) | Permettent d'entraîner notre pipeline Scikit-Learn (TF-IDF + `LogisticRegression(class_weight='balanced')`) pour classifier n'importe quel domaine métier et guider l'extraction dynamique d'entités sans API externe. |
| **F2 (Rétroaction & Sécurité)** | Classes de sécurité (`SE`) et performance (`PE`) de FNFC | Servent à prédire le niveau de risque de sécurité OWASP et calibrer la vérification automatisée de l'Agent Sécurité lors de la boucle arrière. |
| **F3 (Interface)** | Titres, domaines et schémas de 12 secteurs d'activité | Permettent de tester en 1 clic des cas variés (Clinique, Bibliothèque, Hôtellerie, Restauration) avec rendu live immédiat. |

### 2.4 Alternative de repli
Si un volume supérieur d'exemples de code source brut était nécessaire, nous utiliserons le jeu de données Hugging Face `Techta/backend-code-generator-dataset` (descriptions vers code backend Express/FastAPI).

### 2.5 Jeu de test
Un jeu de test de **20 cas d'évaluation** préparé par Assia Nouaoury couvrant :
- 8 cas d'APIs REST métiers (Bibliothèque, Clinique vétérinaire, Hôtellerie, Université, Logistique, Recrutement, E-commerce, Flotte)
- 6 cas de sites web vitrines interactifs
- 6 cas limites ou délibérément ambigus pour évaluer la capacité d'auto-adaptation du modèle et de l'orchestrateur.

### Critères d'acceptation (Vérifiés par le relecteur Anas Mouqine)
- [x] Les datasets réels sont dans `data/external/` et s'ouvrent sans erreur (8 123 lignes).
- [x] La licence autorise l'usage dans un projet de cours.
- [x] Aucune donnée personnelle réelle présente.
- [x] Chaque fonctionnalité du MVP est couverte par la justification de l'entraînement et des tests.
- [x] L'alternative de repli est accessible.
- [x] Le jeu de test (20 cas) est défini.
