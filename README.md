# Multi-Agent Software Development Studio (`multiagent-software`)

**Projet :** Agent multi-agents de développement logiciel  
**Cadre :** Cours *Développement et déploiement d'applications intelligentes* (TP1 à TP6) — Prof. A. Larhlimi  
**Localisation :** `C:\Users\anasm\Documents\ai-dev\multiagent-software`  

---

## 1. Description du Projet

Ce projet implémente un système multi-agents autonome capable de concevoir, implémenter, tester et empaqueter une application logicielle complète à partir d'une simple description textuelle (ex. : *« Créer une API de gestion des étudiants »*).

L'architecture du projet et les livrables de l'usine logicielle suivent rigoureusement les 6 étapes du cycle de vie logiciel :
1. **Cadrage** (`docs/cadrage/`) : Spécification des besoins et user stories (*Agent Analyste*).
2. **Modèle** (`models/`) : Modélisation des données, contrats Pydantic et schémas relationnels (*Agent Architecte*).
3. **API** (`app/`) : Implémentation du backend FastAPI avec routes CRUD (*Agent Développeur*).
4. **Tests & Sécurité** (`tests/`) : Validation automatisée sous pytest et audit statique OWASP (*Agent Testeur* et *Agent Sécurité*) avec **boucle arrière de rétroaction** en cas d'échec.
5. **Interface** (`ui/`) : Interface interactive Streamlit permettant de tester visuellement chaque fonctionnalité (*Agent UI*).
6. **Paquet** (`scripts/`, `Dockerfile`) : Empaquetage conteneurisé Docker et déploiement (*Agent DevOps*).

---

## 2. Installation (3 commandes)

```bash
# 1. Cloner ou se positionner dans le répertoire du projet
cd C:\Users\anasm\Documents\ai-dev\multiagent-software

# 2. Créer et activer l'environnement virtuel
python -m venv .venv
.\.venv\Scripts\Activate.ps1    # Linux / macOS : source .venv/bin/activate

# 3. Installer les dépendances
pip install -r requirements.txt
```

---

## 3. Diagnostic et Vérification

Le projet intègre un outil de diagnostic conforme au standard du cours :

```bash
# Diagnostic complet de l'environnement (Python, dossiers, fichiers, .gitignore)
python scripts/check_setup.py

# Exécution de la suite de tests automatisés
pytest -q
```

---

## 4. Démarrage de l'Application

### A. Lancer l'Interface Utilisateur (Streamlit)
```bash
streamlit run ui/app.py
```
Accédez au tableau de bord à l'adresse : `http://localhost:8501`

### B. Lancer le Backend API (FastAPI)
```bash
uvicorn app.main:app --reload --port 8000
```
Documentation Swagger OpenAPI interactive : `http://localhost:8000/docs`

---

## 5. Structure du Dépôt

```text
multiagent-software/
├── README.md                 # Description, installation et guide d'utilisation
├── requirements.txt          # Versions figées des dépendances
├── pytest.ini                # Configuration d'exécution pytest
├── .gitignore                # Exclusion des artefacts lourds et environnements
├── .env.example              # Variables d'environnement et clés de configuration
│
├── docs/cadrage/             # TP1 : Fiches de cadrage
│   ├── TEMPLATE.md           # Modèle de fiche
│   ├── cas1-analyste-besoins.md
│   ├── cas2-architecte-modele.md
│   └── cas3-orchestrateur-retroaction.md
│
├── data/                     # Exemples de requêtes logicielles prédéfinies
│   └── sample_requests.json
│
├── models/                   # TP2 : Graphe d'état et agents spécialisés
│   ├── state.py              # Schéma de l'état partagé (ProjectState)
│   ├── orchestrator.py       # Orchestrateur central avec rétroaction
│   └── agents/               # Les 6 agents spécialisés
│
├── app/                      # TP3 : API FastAPI exposant l'orchestrateur
│   ├── main.py               # Point d'entrée de l'API
│   └── routers/              # Routeurs REST
│
├── tests/                    # TP4 : Tests pytest
│   ├── conftest.py           # Fixtures de test
│   ├── test_environment.py   # Tests d'environnement et conformité
│   ├── test_cadrage.py       # Validation des fiches de cadrage
│   └── test_orchestrator.py  # Tests unitaires et d'intégration du graphe
│
├── ui/                       # TP5 : Interface interactive
│   └── app.py                # Dashboard Streamlit de pilotage
│
└── scripts/                  # TP6 : Diagnostic et configuration
    ├── check_setup.py        # Diagnostic lisible
    └── setup.ps1             # Automatisation Windows
```

---

## 6. Informations du Projet

| Rôle | Information |
|---|---|
| **Sujet** | Agent multi-agents de développement logiciel (#20) |
| **Auteur** | Anas M |
| **Niveau** | Très avancé |
| **Mécanismes Clés** | Supervision, état partagé, protocole inter-agents, rétroaction en boucle arrière, qualité finale |

