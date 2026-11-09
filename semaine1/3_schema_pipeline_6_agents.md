# Livrable 3 : Schéma du Pipeline à 6 Agents & Architecture Générale (Semaine 1)

**Cours :** Développement et déploiement d'applications intelligentes (Prof. A. Larhlimi)  
**Projet n° 20 :** *Agent multi-agents de développement logiciel*  
**Rédacteur :** Anas Mouqine (Membre A)  
**Relectrice :** Assia Nouaoury (Membre B)  
**Statut :** Soumis à validation encadrant  

---

## 1. Vue d'Ensemble de l'Architecture Générale

L'architecture de notre système est rigoureusement alignée sur les 6 étapes canoniques du cours (*Du cadrage au paquet : TP1 à TP6*). Contrairement aux architectures monolithiques où un seul composant réalise l'ensemble des tâches de façon opaque, notre système décompose le cycle de vie logiciel en **six modules agents spécialisés** :

```
[ Étape 1 ]  Agent Analyste        ➔ Cadrage fonctionnel, extraction d'entités & User stories
[ Étape 2 ]  Agent Architecte       ➔ Modélisation relationnelle & Schémas Pydantic
[ Étape 3 ]  Agent Développeur      ➔ Implémentation du backend FastAPI & Routes CRUD
[ Étape 4 ]  Agent Testeur & Sec.   ➔ Exécution pytest en sandbox & Audit OWASP (Boucle arrière)
[ Étape 5 ]  Agent Interface UI     ➔ Conception de la Web App Vanilla CSS / Streamlit
[ Étape 6 ]  Agent DevOps           ➔ Empaquetage Docker multi-stage & CI/CD
```

Chaque agent respecte le principe de **Responsabilité Unique (SRP)** de la méthode SOLID, communique via une **mémoire partagée typée (Blackboard Pattern)**, et s'appuie sur notre **modèle de Machine Learning entraîné en local** pour la compréhension sémantique des besoins métiers.

---

## 2. Schéma Architectural du Pipeline à 6 Agents

```mermaid
flowchart TD
    %% Entrée Utilisateur
    User([Utilisateur / Développeur]) -->|1. Saisie de la demande en langage naturel| UI[Studio Web Interactif :8000 & Streamlit :8501]
    UI -->|2. Requête POST /api/projects/generate| API[Serveur FastAPI Backend]
    
    %% Moteur d'Orchestration et Mémoire Partagée
    subgraph ORCHESTRATION ["Moteur d'Orchestration Central (MultiAgentOrchestrator)"]
        State[("Mémoire Partagée : ProjectState\n(Blackboard Typé)")]
        ML_Model[("Modèle IA Propre Local\n(models/software_model.joblib)\nEntraîné sur 8 000+ exigences")]
        
        %% Étape 1 : Analyste
        A1["1. Agent Analyste\n(Cadrage & Extraction NLP)"]
        A1 <-->|Inférence sémantique & classification| ML_Model
        A1 -->|01_cadrage_spec.md| State
        
        %% Étape 2 : Architecte
        State --> A2["2. Agent Architecte\n(Modélisation & Schémas)"]
        A2 <-->|Recommandation architecture| ML_Model
        A2 -->|modele_arch.json| State
        
        %% Étape 3 : Développeur
        State --> A3["3. Agent Développeur\n(Code Source FastAPI)"]
        A3 -->|main.py & routers| State
        
        %% Étape 4 : Testeur & Sécurité
        State --> A4["4. Agents Testeur & Sécurité\n(Pytest Sandbox & Audit OWASP)"]
        
        %% Boucle Arrière de Rétroaction
        A4 -.->|Échec tests ou faille OWASP : traceback| A3
        
        %% Étape 5 : Interface UI
        A4 -->|Validation : Code 0 & 100/100| A5["5. Agent UI\n(HTML5, Vanilla CSS & Streamlit)"]
        A5 -->|public/ & ui_app.py| State
        
        %% Étape 6 : DevOps
        State --> A6["6. Agent DevOps\n(Dockerfile & Compose)"]
        A6 -->|Dockerfile & docker-compose.yml| State
    end
    
    %% Sortie et Restitution
    State -->|Dossier d'artefacts validé| Disk[Dossier output/projet-genere/]
    Disk -->|3. Rendu & Prévisualisation Live dans Iframe| UI
    UI -->|4. Inspection des 6 étapes et export| User

    %% Styles des nœuds
    classDef agentStyle fill:#eff6ff,stroke:#2563eb,stroke-width:2px,color:#1e3a8a;
    classDef stateStyle fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#78350f;
    classDef modelStyle fill:#ecfdf5,stroke:#059669,stroke-width:2px,color:#064e3b;
    classDef uiStyle fill:#f5f3ff,stroke:#7c3aed,stroke-width:2px,color:#4c1d95;

    class A1,A2,A3,A4,A5,A6 agentStyle;
    class State stateStyle;
    class ML_Model modelStyle;
    class UI,API uiStyle;
```

---

## 3. Fiches Descriptives des 6 Agents Spécialisés

### 3.1 Agent 1 : Analyste (Étape 1 — Cadrage)
- **Rôle :** Analyser le prompt utilisateur, identifier le domaine d'application métier, extraire les entités logicielles clés et structurer le cahier des charges fonctionnel.
- **Entrées :** `state["user_prompt"]`, `state["project_name"]`.
- **Traitement :** Inférence de notre modèle de Machine Learning (`models/software_model.joblib`), extraction NLP d'entités via `models/nlp_engine.py` (ex. `Livre`, `Animal`, `Chambre`).
- **Sorties produites :**
  - Métadonnées de cadrage dans `state["cadrage"]` (domaine, entités extraites, périmètre inclus/exclu, critères d'acceptation).
  - Artefact documentaire : `01_cadrage_spec.md`.

### 3.2 Agent 2 : Architecte (Étape 2 — Modèle)
- **Rôle :** Concevoir l'architecture technique, les schémas de données relationnels et les contrats d'API formels.
- **Entrées :** `state["cadrage"]`.
- **Traitement :** Modélisation des classes de données typées (`int`, `str`, `float`, `bool`) pour chaque entité identifiée, définition des routes CRUD correspondantes avec pagination et codes HTTP cibles.
- **Sorties produites :**
  - Données d'architecture dans `state["modele"]`.
  - Artefact technique : `modele_arch.json`.

### 3.3 Agent 3 : Développeur (Étape 3 — API)
- **Rôle :** Implémenter le code source Python du backend FastAPI conformément aux spécifications de l'Architecte.
- **Entrées :** `state["cadrage"]`, `state["modele"]`, et le rapport d'erreurs éventuel en cas de rétroaction (`state["test_results"]`).
- **Traitement :** Synthèse modulaire des modèles Pydantic v2 avec validateurs de champs, routes REST adaptées aux entités (`/api/v1/{slug}`), contrôleurs CRUD et gestionnaire centralisé des exceptions. Validation syntaxique préalable via `ast.parse`.
- **Sorties produites :**
  - Code source dans `state["api_code"]`.
  - Artefact exécutable : `main.py`.

### 3.4 Agent 4 : Testeur & Sécurité (Étape 4 — Tests & Audit)
- **Rôle :** Valider rigoureusement le code source produit en exécutant les tests unitaires et en réalisant un audit statique des failles de sécurité.
- **Entrées :** `state["api_code"]["main.py"]`, `state["modele"]`.
- **Traitement :**
  1. *Testeur :* Génération de la suite de tests automatisés `pytest` et exécution en bac à sable isolé (TestClient FastAPI vérifiant les codes 200, 201, 404, 422).
  2. *Sécurité :* Audit statique OWASP par analyse regex et AST (recherche de secrets en clair, injections SQL potentielles, commande shell dangereuses `os.system`).
- **Sorties produites :**
  - Résultats d'exécution dans `state["test_results"]` et `state["security_audit"]`.
  - Artefacts : `test_report.json` et `security_report.json`.
  - *Décision de routage :* Si `exit_code == 0` et `is_secure == True` ➔ Passage à l'Agent 5 (UI). Sinon ➔ Déclenchement de la boucle arrière vers l'Agent 3 (Développeur).

### 3.5 Agent 5 : Interface UI (Étape 5 — Interface)
- **Rôle :** Concevoir une interface utilisateur interactive et responsive, prête pour l'utilisation directe et la démonstration.
- **Entrées :** `state["cadrage"]`, `state["modele"]`.
- **Traitement :** Génération d'une Web App complète en pur Vanilla CSS (variables globales `:root`, mode sombre/clair, sans Tailwind) avec tableau de données et formulaire d'ajout connecté à l'API FastAPI, complétée par un tableau de bord Streamlit.
- **Sorties produites :**
  - Fichiers frontend dans `state["interface_code"]` : `public/index.html`, `public/styles.css`, `public/app.js` et `ui_app.py`.

### 3.6 Agent 6 : DevOps (Étape 6 — Paquet)
- **Rôle :** Empaqueter l'ensemble de l'application logicielle pour garantir sa portabilité et sa reproductibilité en environnement conteneurisé.
- **Entrées :** Ensemble des artefacts du projet dans `state`.
- **Traitement :** Génération d'un `Dockerfile` multi-stage optimisé (Python 3.11-slim, utilisateur non-root pour la sécurité), d'un fichier `docker-compose.yml` orchestrant l'API et l'UI, et d'un workflow CI GitHub Actions.
- **Sorties produites :**
  - Configurations dans `state["devops_config"]` : `Dockerfile`, `docker-compose.yml`, `.github/workflows/ci.yml`.

---

## 4. Spécification Formelle de la Mémoire Partagée (`ProjectState`)

Pour éviter tout couplage fort entre les agents et garantir la conformité aux principes SOLID, tous les échanges de données s'effectuent à travers le contrat de type `ProjectState` défini dans [`models/state.py`](../models/state.py) :

```python
class ProjectState(TypedDict, total=False):
    # Données d'entrée et identification
    project_id: str
    project_name: str
    user_prompt: str
    timestamp: str

    # État d'avancement
    stage: str          # cadrage | modele | api | tests | interface | devops | complete
    status: str         # pending | in_progress | failed | complete
    retry_count: int    # Compteur de boucle arrière (0 à 3)

    # Artefacts produits par chaque étape
    cadrage: Dict[str, Any]           # Domaine, entités extraites, user stories
    modele: Dict[str, Any]            # Schémas relationnels, routes planifiées
    api_code: Dict[str, str]          # main.py, routeurs
    test_code: Dict[str, str]         # test_main.py
    test_results: Dict[str, Any]      # code retour pytest, tracebacks
    security_audit: Dict[str, Any]    # score OWASP, vulnérabilités détectées
    interface_code: Dict[str, str]    # public/index.html, styles.css, app.js, ui_app.py
    devops_config: Dict[str, str]     # Dockerfile, docker-compose.yml

    # Dictionnaire universel des artefacts texte et journal d'audit
    artifacts: Dict[str, str]
    history: List[Dict[str, Any]]
```

---

## 5. Mécanisme de Boucle Arrière (Feedback Loop & Auto-Guérison)

Le graphe ci-dessous illustre le déroulement temporel et le fonctionnement du mécanisme d'auto-guérison en cas d'erreur détectée lors des tests ou de l'audit de sécurité :

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Développeur / Utilisateur
    participant Orch as Orchestrateur Central
    participant Archi as Agent Architecte
    participant Codeur as Agent Développeur
    participant QA as Agents Testeur & Sécurité
    participant UI as Agent UI

    Dev->>Orch: Soumission du prompt logiciel
    Orch->>Archi: Modélisation des entités
    Archi-->>Orch: modele_arch.json validé
    
    Orch->>Codeur: Génération de l'API FastAPI
    Codeur-->>Orch: main.py généré (Itération 0)
    
    Orch->>QA: Exécution sandbox pytest & audit OWASP
    alt Anomalie détectée (Erreur test ou faille sécurité)
        QA-->>Orch: ÉCHEC (Traceback & alertes sécurité)
        Note over Orch: Incrémentation retry_count (max 3)
        Orch->>Codeur: Boucle Arrière : rapport d'erreur & demande de correction
        Codeur->>Codeur: Analyse du traceback & correction du code
        Codeur-->>Orch: main.py corrigé (Itération 1)
        Orch->>QA: Nouveau passage de validation
        QA-->>Orch: SUCCÈS (0 erreur, 100% conformité)
    else Code initialement valide
        QA-->>Orch: SUCCÈS direct
    end

    Orch->>UI: Génération de l'interface adaptée aux entités
    UI-->>Orch: Web App & Dashboard prêts
    Orch-->>Dev: Application complète opérationnelle et prévisualisable
```

### Règles de convergence de la boucle arrière :
1. **Transmission ciblée :** L'agent Développeur ne reçoit que le diff d'erreur et le traceback précis pour cibler la correction.
2. **Plafond d'arrêt de sécurité :** Si après 3 itérations successives l'erreur persiste, l'orchestrateur interrompt la boucle et consigne l'anomalie dans le journal d'audit pour arbitrage humain, éliminant tout risque de blocage ou de boucle infinie.

