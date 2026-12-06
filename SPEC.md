# Specification: Multi-Agent Software Development Studio (`multiagent-software`)

**Project Title:** Multi-Agent Software Development Studio  
**Location:** `C:\Users\anasm\Documents\ai-dev\multiagent-software`  
**Domain Focus:** Specialized Python + Vanilla SQL & Algorithmic Studio  
**Architecture:** 6-Stage Pipeline with Backward Feedback Loop (*Cadrage → Modèle → Code/API → Tests/Sécurité → Interface/Studio → Paquet*)  
**Authors:** Anas Mouqine & Assia Nouaoury  
**Status:** APPROVED Specification — Week 2 Transition  

---

## 1. Objective & Strategic Vision

The **Multi-Agent Software Development Studio** is an autonomous, deterministic, and modular software engineering framework that transforms natural language engineering prompts (in French or English) into fully verified, standard-compliant, and containerized Python and SQL software modules.

Rather than generating opaque or untestable web applications, the studio is strictly focused on the **"Python + Vanilla SQL & Algorithmic Studio" triad**, ensuring 100% deterministic local verification, academic rigor, and adherence to foundational software engineering principles:

```mermaid
graph TD
    subgraph Triad ["The 3 Engineering Archetypes (Core Triad)"]
        P1["Pillar 1: Algorithmic Modules<br/>• Data Structures (LRU Cache, Graph, Tree)<br/>• Time & Space Complexity (O(1), O(N), O(N log N))<br/>• Boundary Test Suites (Empty inputs, Negatives)"]
        P2["Pillar 2: Relational SQL & Schemas<br/>• Normalized 3NF DDL (CREATE TABLE, FOREIGN KEY)<br/>• Integrity Constraints (NOT NULL, CHECK, UNIQUE)<br/>• Analytical Queries (JOIN, GROUP BY, Aggregates)"]
        P3["Pillar 3: Python CRUD Services<br/>• FastAPI REST Endpoints<br/>• Standard Library sqlite3 (Safe Parameterized ?)<br/>• Pydantic v2 Contract Validation"]
    end
```

The system executes a strictly ordered 6-stage lifecycle guided by our **own locally trained Machine Learning model** (`models/software_model.joblib`), with an orchestrator managing a shared memory blackboard (`ProjectState`) and a closed-loop backward feedback mechanism for automated code self-healing.

---

## 2. Capability Map & Module Responsibilities

The system is decomposed into decoupled, single-responsibility modules following SOLID principles:

| Module ID | Component & File | Responsibility | Primary Inputs | Output Artifacts |
|---|---|---|---|---|
| `orchestrator` | Pipeline Orchestrator<br/>(`models/orchestrator.py`, `models/state.py`) | Coordinates agent transitions, maintains `ProjectState` blackboard, manages quality gates, and controls the backward self-healing loop (max 3 retries). | User Prompt | `state.json`, execution logs |
| `cadrage` | Agent Analyste<br/>(`models/agents/analyste.py`) | Interrogates local ML classifier; predicts `task_type` (`ALGO_COMPUTE`, `SQL_RELATIONAL`, `REST_API_CRUD`), complexity class, and domain entities; formalizes scope and acceptance criteria. | User Prompt, `software_model.joblib` | `01_cadrage_spec.md`, `spec.json` |
| `modele` | Agent Architecte<br/>(`models/agents/architecte.py`) | Generates formal 3NF relational DDL (`schema.sql`), Pydantic v2 schemas (`schemas.py`), typed dataclass/function contracts (`models.py`), and architecture specs. | `01_cadrage_spec.md` | `02_modele_arch.md`, `schema.sql`, `schemas.py`, `models.py` |
| `code` / `api` | Agent Développeur<br/>(`models/agents/developpeur.py`) | Implements clean Python logic (PEP 8, SOLID) and standard library `sqlite3` data operations using strictly parameterized queries (`?` placeholders). | `02_modele_arch.md`, `schema.sql` | `module.py`, `database.py`, `routers/`, `main.py` |
| `tests` / `securite` | Agent Testeur & Agent Sécurité<br/>(`models/agents/testeur.py`, `models/agents/securite.py`) | Generates exhaustive `pytest` boundary test suites; executes tests in a subprocess sandbox; performs AST static analysis to prohibit f-strings in SQL calls (OWASP A03). Rejects code on failure. | Generated Python & SQL code | `tests/test_suite.py`, `test_report.json`, `security_audit.md` |
| `interface` | Agent UI<br/>(`models/agents/interface_ui.py`) | Builds an interactive Streamlit testing playground with pipeline traces, live in-memory (`:memory:`) SQLite query execution, and security/test badges. | `ProjectState`, generated artifacts | `ui/app.py` (Streamlit Studio Lab) |
| `paquet` | Agent DevOps<br/>(`models/agents/devops.py`) | Produces minimal `Dockerfile` (`python:3.11-slim`), `docker-compose.yml`, automated regression runner, and documentation. | Output directory | `Dockerfile`, `docker-compose.yml`, `run_benchmarks.py`, `README.md` |

**Build & Execution Order:**  
`orchestrator` → `cadrage` (Analyste) → `modele` (Architecte) → `code` (Développeur) → `tests` (Testeur & Sécurité) → `interface` (UI) → `paquet` (DevOps)

---

## 3. System Architecture & Backward Feedback Loop

```mermaid
flowchart TD
    Prompt["User Engineering Prompt (FR / EN)"] --> ML["Local NLP/ML Classifier (TF-IDF + Joblib)"]
    ML --> Orch["Pipeline Orchestrator (StateGraph)"]

    subgraph Pipeline ["Sequential 6-Stage Pipeline with Auto-Healing"]
        S1["1. Cadrage (Agent Analyste)<br/>• Task Type & Domain<br/>• Complexity Target<br/>• Acceptance Criteria"] 
        --> S2["2. Modèle (Agent Architecte)<br/>• 3NF DDL (schema.sql)<br/>• Pydantic v2 Models<br/>• Function Signatures"]
        
        S2 --> S3["3. Code & SQL (Agent Développeur)<br/>• Algorithmic Logic (PEP 8)<br/>• Safe sqlite3 Queries (?)<br/>• FastAPI CRUD Service"]
        
        S3 --> S4["4. Sandbox & Pytest (Agent Testeur / Sécurité)<br/>• Subprocess Pytest Execution<br/>• Boundary Condition Testing<br/>• AST Static SQL Injection Audit"]
        
        S4 -- "Tests FAIL or Security Risk (Max 3 Loops)" --> S3
        
        S4 -- "All Tests PASS & Audit Clean" --> S5["5. Studio Lab (Agent UI)<br/>• Streamlit Multi-tab UI<br/>• In-Memory SQLite Sandbox<br/>• Live Execution & Badges"]
        
        S5 --> S6["6. Packaging (Agent DevOps)<br/>• Minimal Dockerfile (3.11-slim)<br/>• docker-compose.yml<br/>• Benchmark Test Runner"]
    end

    Orch --> Pipeline
    Pipeline --> Deliverables["Deliverables: Python Module · schema.sql · test_suite.py · Streamlit Lab · Docker"]
```

### 3.1 The Backward Feedback Loop (Auto-Healing)
1. **Trigger Condition:** The Test/Security stage marks `passed = False` if either:
   - Subprocess `pytest` exits with a non-zero code (assertion failure, runtime exception, timeout).
   - AST analysis flags unparameterized SQL execution (e.g., `cursor.execute(f"SELECT ... {var}")` or string concatenation).
2. **Contextual Handoff:** The orchestrator packages the exact compiler tracebacks, failed test names, and AST security line numbers into `state["errors"]` and `state["history"]`.
3. **Targeted Correction:** Execution routes back to `AgentDéveloppeur`. The developer reads the failure context, adjusts the implementation or query parameters, and re-submits.
4. **Safety Ceiling:** The backward loop enforces a strict limit of **3 retries** (`retry_count <= 3`). If issues persist after 3 cycles, the pipeline terminates gracefully with an actionable diagnostic report.

### 3.2 Shared Memory Contract (`ProjectState`)
The entire multi-agent workflow coordinates through a strongly typed dictionary defined in [models/state.py](file:///c:/Users/anasm/Documents/ai-dev/multiagent-software/models/state.py):

```python
from typing import TypedDict, Optional, List, Dict, Any

class ProjectState(TypedDict, total=False):
    """Shared blackboard contract between all multi-agent lifecycle stages."""
    project_id: str
    project_name: str
    user_prompt: str
    stage: str  # "cadrage" | "modele" | "api" | "tests" | "interface" | "paquet" | "complete" | "failed"

    # Triad Classification & Constraints
    task_type: str             # "ALGO_COMPUTE" | "SQL_RELATIONAL" | "REST_API_CRUD"
    complexity_class: str      # "O_1" | "O_N" | "O_N_LOG_N" | "O_N_SQ"
    owasp_risk: str            # "SQL_INJECTION" | "INPUT_VALIDATION" | "STANDARD"

    # Stage Artifacts
    cadrage: Dict[str, Any]        # Functional spec, scope, acceptance criteria
    modele: Dict[str, Any]         # Relational entities, schema_sql, pydantic schemas
    api_code: Dict[str, str]       # Relative file path -> Python source code content
    test_code: Dict[str, str]      # Relative file path -> Pytest test code
    test_results: Dict[str, Any]   # exit_code, passed, failed, stdout, tracebacks
    security_audit: Dict[str, Any] # score, ast_violations, status
    interface_code: Dict[str, str] # Streamlit / UI files
    devops_config: Dict[str, str]  # Dockerfile, docker-compose, scripts

    # Orchestration & Self-Healing Metadata
    retry_count: int               # Incremented upon each backward loop trigger
    max_retries: int               # Maximum retry ceiling (default: 3)
    history: List[Dict[str, Any]]  # Sequential audit trail of decisions and handoffs
    errors: List[str]              # Active error diagnostics passed to developer
```

---

## 4. Repository Layout & Output Artifacts

### 4.1 Development Repository Structure
```
Documents/ai-dev/multiagent-software/
├── SPEC.md                             # This architectural specification
├── CONSTRAINTS.md                      # Quality guidelines & non-negotiable rules
├── requirements.txt                    # Core dependencies (FastAPI, Scikit-Learn, Pytest, Streamlit)
├── .env.example                        # Local environment settings
├── Dockerfile                          # Studio container specification
├── docker-compose.yml                  # Local development compose setup
│
├── data/
│   ├── sample/software_prompts.json    # Canonical dataset covering the 3 archetypes
│   └── external/                       # Reference prompts (HumanEval, Spider-style SQL)
│
├── models/                             # ML Engine & Multi-Agent Core
│   ├── classifier.py                   # Intent & complexity inference engine
│   ├── nlp_engine.py                   # TF-IDF feature extraction pipeline
│   ├── orchestrator.py                 # Sequential state graph & feedback loop controller
│   ├── state.py                        # ProjectState TypedDict contract
│   ├── software_model.joblib           # Trained local Scikit-Learn model artifact
│   └── agents/                         # The specialized pipeline agents
│       ├── base.py                     # BaseAgent abstract class
│       ├── analyste.py                 # Stage 1: Cadrage & Scope
│       ├── architecte.py               # Stage 2: 3NF DDL & Contract Design
│       ├── developpeur.py              # Stage 3: Python Algorithms & sqlite3 Code
│       ├── testeur.py                  # Stage 4a: Pytest Boundary Test Runner
│       ├── securite.py                 # Stage 4b: AST SQL Injection Auditor
│       ├── interface_ui.py             # Stage 5: Streamlit Studio Lab Generator
│       └── devops.py                   # Stage 6: Docker & Benchmark Packager
│
├── app/                                # FastAPI application exposing the multi-agent studio
│   ├── main.py                         # API entrypoint
│   └── routers/                        # Generation and inspection endpoints
│
├── ui/                                 # Interactive Streamlit Web Studio
│   └── app.py                          # Multi-tab test lab and live sandbox
│
├── scripts/                            # Operational & Training Scripts
│   ├── train.py                        # Model training and joblib export script
│   └── check_setup.py                  # Environment verification script
│
├── tests/                              # Unit & integration tests for the studio itself
│   ├── test_model.py
│   ├── test_cadrage.py
│   └── test_orchestrator.py
│
└── output/                             # Generated target projects land here
    └── [project_id]/
        ├── 01_cadrage_spec.md          # Stage 1: Functional specification
        ├── 02_modele_arch.md           # Stage 2: Architecture documentation
        ├── schema.sql                  # Stage 2: Normalized 3NF SQLite DDL
        ├── module.py / main.py         # Stage 3: Python implementation
        ├── database.py                 # Stage 3: Parameterized sqlite3 helper
        ├── tests/
        │   └── test_suite.py           # Stage 4: Pytest boundary test suite
        ├── test_report.json            # Stage 4: Pytest execution metrics
        ├── security_audit.md           # Stage 4: AST OWASP security report
        ├── studio_lab.py               # Stage 5: In-memory Streamlit playground
        ├── Dockerfile                  # Stage 6: Standalone packaging
        └── README.md                   # Stage 6: Usage and verification guide
```

---

## 5. Quality, Coding Rules & Guardrails

- **Core Philosophy:** **"Readability and Order > Speed and Complex Interconnections"**. Prefer clear, standard, and self-documenting code over clever one-liners or heavy abstractions.
- **Python Standard Library First:** Leverage Python 3.11+ built-in modules (`sqlite3`, `ast`, `timeit`, `cProfile`, `dataclasses`, `typing`). Avoid introducing external ORM frameworks for core data operations.
- **Relational 3NF Standards:** Every generated SQL schema must strictly define table primary keys, explicit foreign key constraints (`REFERENCES` with `ON DELETE`), and data integrity checks (`NOT NULL`, `CHECK`).
- **OWASP A03 SQL Injection Prevention:** String interpolation, string formatting, and f-strings inside SQL execution functions (e.g. `cursor.execute(f"SELECT ...")`) are strictly forbidden. All dynamic values must be passed via standard parameterized query tuples (`?` placeholders).
- **Deterministic Sandboxed Verification:** Testing must never be mocked or simulated. The test runner executes real subprocess `pytest` instances against the generated code and captures exit codes, stdout, and tracebacks.
- **Low-Cardinality Structured Logging:** Every agent step logs stable message formats with structured contextual payloads to facilitate debugging and tracing.

---

## 6. Boundaries

- **Always Do:** Validate Python syntax with `ast.parse` before saving code; check SQL statements against SQLite syntax rules; write all project artifacts inside `C:\Users\anasm\Documents\ai-dev\multiagent-software\`; log every agent handoff and retry event.
- **Ask First:** Adding heavy external third-party dependencies (e.g. heavy ORMs, cloud SDKs) or modifying the core 6-stage lifecycle order.
- **Never Do:** Call external closed commercial LLM APIs (OpenAI, Gemini, Claude) for core generation; store project files in default scratch folders (`.gemini/antigravity/scratch`); allow unparameterized SQL queries in generated code; loop indefinitely in the feedback cycle beyond the 3-retry limit.
