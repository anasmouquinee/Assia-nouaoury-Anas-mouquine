# Specification: Multi-Agent Software Development System (ai-dev)

**Project Title:** Multiagent Software  
**Location:** `C:\Users\anasm\Documents\ai-dev\multiagent-software`  
**Architecture:** 6-Stage Pipeline (*Cadrage → Modèle → API → Tests → Interface → Paquet*)  
**Status:** DRAFT — Awaiting User Approval  

---

## 1. Objective

Build an autonomous, modular multi-agent software engineering framework that transforms a natural language project request (e.g., *"Créer une API de gestion des étudiants"*) into a fully tested, interactive, and containerized application. The system strictly follows the 6-stage engineering lifecycle (**Cadrage → Modèle → API → Tests → Interface → Paquet**) with an orchestrator, shared memory state, and automated backward feedback loops for self-healing.

---

## 2. Capability Map & Module Responsibilities

The system is decomposed into 7 decoupled modules following SOLID and Single Responsibility principles:

| Module ID | Component | Responsibility | Depends On | Output Artifacts |
|---|---|---|---|---|
| `orchestrator` | Pipeline Orchestrator | Manages shared state, agent sequencing, quality gates, and backward feedback loops. | None | `state.json`, pipeline logs |
| `cadrage` | Agent Analyste | Extracts requirements, user stories, functional scope, and acceptance criteria. | `orchestrator` | `01_cadrage_spec.md`, `spec.json` |
| `modele` | Agent Architecte | Designs data entities, database schemas, API contracts, and architecture diagrams. | `cadrage` | `02_modele_arch.md`, `schemas.py`, `models.py` |
| `api` | Agent Développeur | Implements FastAPI REST endpoints, CRUD operations, services, and error handling. | `modele` | `routers/`, `services/`, `main.py` |
| `tests` | Agent Testeur & Sécurité | Generates/executes Pytest test suites and audits for OWASP security flaws. Initiates backward loop on failure. | `api` | `tests/`, `test_report.json`, `security_audit.md` |
| `interface` | Agent UI | Generates an interactive web testing GUI (Streamlit / HTML dashboard) connected to the API. | `api`, `tests` | `frontend/app.py` |
| `paquet` | Agent DevOps | Generates `Dockerfile`, `docker-compose.yml`, environment configuration, and deployment README. | `interface` | `Dockerfile`, `docker-compose.yml`, `README.md` |

**Build Order:** `orchestrator` → `cadrage` → `modele` → `api` → `tests` → `interface` → `paquet`

---

## 3. System Architecture & Backward Feedback Loop

```
                        [ User Prompt: "Créer une API ..." ]
                                        │
                                        ▼
┌───────────────────────────────────────────────────────────────────────────────┐
│                          ORCHESTRATOR (StateGraph)                            │
│                 Shared State (Blackboard) · Step Logging                      │
└───────────────────────────────────────────────────────────────────────────────┘
       │                 │                │               │              │               │
     Step 1            Step 2           Step 3          Step 4         Step 5          Step 6
    CADRAGE            MODÈLE            API            TESTS         INTERFACE        PAQUET
  (Analyste)        (Architecte)     (Développeur)   (Test/Sécu)        (UI)          (DevOps)
       │                 │                │               │              │               │
       ▼                 ▼                ▼               ▼              ▼               ▼
┌──────────────┐  ┌──────────────┐ ┌──────────────┐ ┌───────────┐ ┌──────────────┐ ┌───────────┐
│01_cadrage.md │─▶│02_modele.py  │─▶│FastAPI Code  │─▶│Pytest &   │─▶│Streamlit UI  │─▶│Dockerfile │
│spec.json     │  │schemas.py    │  │routers/     │  │OWASP Scan │  │frontend/     │  │docker-    │
└──────────────┘  └──────────────┘ └──────────────┘ └───────────┘ └──────────────┘  │compose.yml│
                                          ▲               │                         └───────────┘
                                          │  [Tests FAIL] │
                                          └─── Rejection ─┘
                                             (Max 3 loops)
```

### Shared Memory Contract (`ProjectState`)
```python
from typing import TypedDict, Optional, List, Dict, Any

class ProjectState(TypedDict):
    project_name: str
    user_prompt: str
    stage: str # "cadrage" | "modele" | "api" | "tests" | "interface" | "paquet" | "done"
    cadrage: Dict[str, Any]       # Functional spec, features, acceptance criteria
    modele: Dict[str, Any]        # Entity relations, schemas, data contracts
    api_code: Dict[str, str]      # File paths and source code contents
    test_suite: Dict[str, str]    # Test files and test runners
    test_results: Dict[str, Any]  # Exit codes, failures, stdout, tracebacks
    security_audit: Dict[str, Any]# Security scan findings, vulnerabilities
    interface_code: Dict[str, str]# Frontend UI files
    devops_config: Dict[str, str] # Dockerfile, docker-compose, scripts
    retry_count: int              # Incremented on backward loop (Max: 3)
    history: List[str]            # Audit trail of decisions and handoffs
```

---

## 4. Project Layout

```
Documents/ai-dev/multiagent-software/
├── SPEC.md                      # This specification
├── CONSTRAINTS.md               # Quality and architectural guardrails
├── pyproject.toml               # Dependencies (FastAPI, LangGraph/StateEngine, Pytest, Streamlit)
├── .env.example                 # Local environment settings (HOST, PORT, MODEL_PATH)
│
├── src/
│   ├── __init__.py
│   ├── main.py                  # CLI entrypoint for running the multi-agent system
│   │
│   ├── core/                    # Core orchestration engine
│   │   ├── __init__.py
│   │   ├── state.py             # ProjectState TypedDict definition
│   │   ├── orchestrator.py      # State graph and backward loop controller
│   │   └── sandbox.py           # Subprocess runner for executing pytest & linters
│   │
│   └── agents/                  # The 6 specialized pipeline agents
│       ├── __init__.py
│       ├── base_agent.py        # Abstract base agent interface
│       ├── analyste.py          # Stage 1: Cadrage
│       ├── architecte.py        # Stage 2: Modèle
│       ├── developpeur.py       # Stage 3: API
│       ├── testeur_securite.py  # Stage 4: Tests & Sécurité
│       ├── interface_ui.py      # Stage 5: Interface
│       └── devops.py            # Stage 6: Paquet
│
├── tests/                       # Unit tests for the multi-agent engine itself
│   ├── test_state.py
│   ├── test_agents.py
│   └── test_orchestrator_loop.py
│
└── output/                      # Generated target software projects land here
    └── [generated-project-name]/
        ├── cadrage/
        ├── models/
        ├── api/
        ├── tests/
        ├── frontend/
        └── Dockerfile
```

---

## 5. Quality & Coding Rules

- **KISS & Readability**: Clean Python 3.11+, typed with Pydantic and `typing`. Avoid opaque magic; prefer explicit, debuggable class and function signatures.
- **SOLID**: Each agent inherits from `BaseAgent` with a clean `execute(state: ProjectState) -> ProjectState` contract.
- **Real Verification**: Testing doesn't fake outputs; `sandbox.py` invokes real subprocess `pytest` execution against generated code.
- **Controlled Retries**: Backward feedback loops are capped at **3 retries** with clear diagnostics logged if failure persists.

---

## 6. Boundaries

- **Always Do**: Write structured logs for every agent handoff; format generated files cleanly; verify syntax with `ast.parse` before writing.
- **Ask First**: Introducing external orchestration dependencies beyond the core standard library and chosen agent runner.
- **Never Do**: Save anything in the profile scratch directory (`.gemini/antigravity/scratch`); overwrite user code without logging.

