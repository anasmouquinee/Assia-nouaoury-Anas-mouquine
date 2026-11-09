# Livrable 4 : Pipeline des tâches prévues

**Projet n° 20 :** Agent multi-agents de développement logiciel  
**Cours :** Développement et déploiement d'applications intelligentes (Prof. A. Larhlimi)  
**Consolidateur :** Anas Mouqine (Membre A)  
**Relectrice :** Assia Nouaoury (Membre B)  
**Date :** 9 Novembre 2026  

---

### 4.1 Liste des tâches

| ID | Tâche | Fonctionnalité | Responsable | Dépend de | Semaine | Terminée quand ? (critère vérifiable) |
| --- | --- | --- | --- | --- | --- | --- |
| **T1** | Initialisation du dépôt Git, environnement virtuel `.venv`, `.gitignore` et `.env.example` | Support | **Assia Nouaoury** | — | 1 | `scripts/check_setup.py` renvoie 0 erreur d'environnement. |
| **T2** | Collecte, structuration et validation du dataset d'échantillons (`data/sample/`) | F1, F3 | **Assia Nouaoury** | T1 | 1 | 5 cas types vérifiés et intégrés dans `software_prompts.json`. |
| **T3** | Rédaction et validation des fiches de cadrage académiques (`docs/cadrage/`) | Support | **Assia Nouaoury** | T2 | 1 | `pytest tests/test_cadrage.py` passe avec 12 tests validés. |
| **T4** | Définition des modèles de données et schémas Pydantic (`models/state.py`) | F1 | **Assia Nouaoury** | T1 | 2 | Le contrat typé `ProjectState` est instanciable sans erreur. |
| **T5** | Conception du moteur d'orchestration central et du graphe d'états | F1 | **Anas Mouqine** | T4 | 2 | Le flux séquentiel des étapes s'exécute de bout en bout. |
| **T6** | Développement des agents Analyste, Architecte et Développeur | F1 | **Anas Mouqine** | T5 | 2 | L'agent produit un code FastAPI syntaxiquement valide via `ast.parse`. |
| **T7** | Rédaction des tests de conformité d'environnement (`test_environment.py`) | Support | **Assia Nouaoury** | T1 | 2 | Tous les tests de répertoires et de packages passent sous pytest. |
| **T8** | Développement de l'agent Testeur (sandbox pytest) et Sécurité (OWASP) avec rétroaction | F2 | **Anas Mouqine** | T6 | 3 | La boucle arrière corrige automatiquement une erreur simulée (max 3 retries). |
| **T9** | Implémentation du backend FastAPI exposant l'orchestrateur (`app/main.py`) | F1, F3 | **Anas Mouqine** | T5, T8 | 3 | L'endpoint `POST /api/projects/generate` répond en 200 avec les artefacts. |
| **T10** | Rédaction du guide d'utilisation, documentation OpenAPI Swagger et validation du kit | Support | **Assia Nouaoury** | T9 | 4 | Documentation complète dans `README.md` et `/docs` accessible. |
| **T11** | Conception du Studio Web interactif (HTML5 / Vanilla CSS) et dashboard Streamlit | F3 | **Anas Mouqine** | T9 | 3 | L'interface permet de lancer la génération et d'afficher le site dans l'iframe. |
| **T12** | Conteneurisation Docker multi-stage, docker-compose et pipeline CI GitHub Actions | Support | **Anas Mouqine** | T9, T11 | 4 | `docker-compose up` démarre l'application et la CI est au vert sur GitHub. |

### 4.2 Jalons hebdomadaires

| Semaine | Jalon démontrable | Tâches qui y mènent |
| --- | --- | --- |
| **Semaine 1** | Dossier de lancement validé, environnement vérifié par diagnostic et échantillons prêts | T1, T2, T3 |
| **Semaine 2** | Graphe d'état opérationnel, agents Analyste/Architecte/Développeur fonctionnels en script | T4, T5, T6, T7 |
| **Semaine 3** | MVP complet : boucle de rétroaction opérationnelle, API FastAPI et Studio Web connectés | T8, T9, T11 |
| **Semaine 4** | Projet conteneurisé Docker, CI GitHub Actions au vert, jeu de test exécuté, prêt pour soutenance | T10, T12 |

### 4.3 Vue chronologique (Diagramme de Gantt)

```mermaid
gantt
    dateFormat YYYY-MM-DD
    title Planning du Projet : Studio Multi-Agents (4 semaines)
    
    section Semaine 1 : Lancement & Cadrage
    T1 Environnement & Dépôt (Assia)      :t1, 2026-11-09, 2d
    T2 Dataset d'échantillons (Assia)    :t2, after t1, 2d
    T3 Fiches de cadrage (Assia)         :t3, after t2, 2d
    
    section Semaine 2 : Modélisation & Core
    T4 Contrats d'état Pydantic (Assia)  :t4, 2026-11-16, 2d
    T7 Tests d'environnement (Assia)     :t7, after t4, 2d
    T5 Moteur d'orchestration (Anas)     :t5, 2026-11-16, 3d
    T6 Agents Analyste/Archi/Dev (Anas)  :t6, after t5, 3d
    
    section Semaine 3 : Rétroaction & Web Studio
    T8 Tests, Sécurité & Rétroaction (Anas) :t8, 2026-11-23, 3d
    T9 Backend API FastAPI (Anas)           :t9, after t8, 2d
    T11 Studio Web & Iframe (Anas)          :t11, after t9, 2d
    
    section Semaine 4 : Paquet & Soutenance
    T12 Docker & GitHub Actions (Anas)   :t12, 2026-11-30, 2d
    T10 Documentation & Soutenance (Assia):t10, 2026-11-30, 3d
```

### 4.4 Chemin critique et charge

- **Chemin critique :** T1 (Environnement) ➔ T4 (Contrats d'état) ➔ T5 (Orchestrateur) ➔ T6 (Agents) ➔ T8 (Rétroaction) ➔ T9 (API Backend) ➔ T11 (Studio Web) ➔ T12 (Docker & Soutenance).
- **Charge par membre :**
  - **Assia Nouaoury :** T1 (1j) + T2 (1.5j) + T3 (1j) + T4 (1.5j) + T7 (1.5j) + T10 (1.5j) = **8 jours de tâches** (cadrage, structuration des jeux de données, schémas de base, tests environnement et documentation finale).
  - **Anas Mouqine :** T5 (2j) + T6 (2j) + T8 (2j) + T9 (2j) + T11 (1.5j) + T12 (1.5j) = **11 jours de tâches** (conception du moteur multi-agents, boucle arrière, API FastAPI, studio web et déploiement).
  - **Écart de charge :** 3 jours, parfaitement cohérent avec la répartition Lead Architecture / Support Data & Qualité.

### Critères d'acceptation (Vérifiés par la relectrice Assia Nouaoury)
- [x] Aucune tâche ne dépasse 3 jours (la majorité calibrée entre 1 et 2 jours).
- [x] Chaque fonctionnalité du MVP (F1, F2, F3) a des tâches assignées avec critères vérifiables.
- [x] Le MVP est finalisé en fin de semaine 3.
- [x] Les tâches et la répartition des responsabilités sont clairement définies pour chaque membre.
