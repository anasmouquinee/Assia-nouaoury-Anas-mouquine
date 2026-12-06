# Multi-Agent Software Development Studio (`multiagent-software`) — Complete Technical Deep Dive & Presentation Guide (English)

> **Course Context:** *Development and Deployment of Intelligent Applications* (TP1–TP6) — Prof. A. Larhlimi  
> **Author:** Anas M  
> **Repository Root:** `C:\Users\anasm\Documents\ai-dev\multiagent-software`

---

## 1. Executive Summary (How to Pitch This Project in 60 Seconds)

**Multi-Agent Software Development Studio** is an autonomous **AI Software Factory** written in Python. From a single natural-language requirement in French or English (e.g., *"Créer un site web pour une ecole nomme ensi"*, *"fais un convertisseur d'argent"*, or *"Build a secure FastAPI legal case management CRUD API"*), a pipeline of **6 specialized agents** collaborates through a shared Blackboard state (`ProjectState`) to produce:

1. A structured **Product Requirements Document / Cadrage** (`docs/cadrage/SPEC.md`),
2. **Pydantic v2 entity models & typed REST API contracts**,
3. Executable **FastAPI backend source code** (`app/main.py`) with AST-safe expression evaluation, parameterized SQLite persistence, realistic domain seed data, and optional OWASP `X-API-Key` security,
4. An automatically generated and **actually executed `pytest` test suite** inside an isolated temporary subprocess,
5. A static **AST security audit** (`OWASP Top 10`: SQL injection visitor, hardcoded secret scanner, typing compliance, Pydantic validation),
6. A responsive **HTML5 + Vanilla CSS + JavaScript** frontend (plus a generated Streamlit companion app `ui_app.py`), and
7. Ready-to-deploy **Docker packaging** (`Dockerfile`, `docker-compose.yml`, `requirements.txt`, `README.md`).

Unlike fragile prototypes that call a cloud LLM API for every prompt at runtime, this system embeds its **own calibrated, local 4-Head Scikit-Learn model** (`models/software_model.joblib`), bilingual **NLP extractors** (`models/nlp_engine.py`), capability-driven code builders, and a **closed-loop feedback gate** that automatically sends failing or insecure code back to the Developer agent before generating the UI and Docker package.

---

## 2. System Architecture & Closed-Loop Orchestration

```mermaid
flowchart TD
    User["User Prompt (FR / EN) + Optional Project Name"] --> UI["FastAPI Web Studio (:8000) or Streamlit UI (:8501)"]
    UI --> Orch["MultiAgentOrchestrator (models/orchestrator.py)"]
    Orch --> State[("Shared Blackboard: ProjectState TypedDict")]

    Orch --> S1["Stage 1: AgentAnalyste (Cadrage / PRD)"]
    S1 --> ML["Local 4-Head Scikit-Learn Model + NLP Engine"]
    ML --> S1

    S1 --> S2["Stage 2: AgentArchitecte (Entities & API Contracts)"]
    S2 --> S3["Stage 3: AgentDeveloppeur (FastAPI + SQLite + Domain Seeds)"]
    S3 --> S4A["Stage 4a: AgentTesteur (Isolated subprocess pytest)"]
    S4A --> S4B["Stage 4b: AgentSecurite (AST Security & OWASP Audit)"]

    S4B --> Gate{"test_results.exit_code == 0 AND security_audit.is_secure == True?"}
    Gate -- "No & retry_count <= max_retries (default 3)" --> S3
    Gate -- "No & retries exhausted" --> Fail["stage = 'failed' (HTTP 500 or diagnostic stop)"]
    Gate -- "Yes" --> S5["Stage 5: AgentInterfaceUI (HTML5 + Vanilla CSS + JS + Streamlit)"]
    S5 --> S6["Stage 6: AgentDevOps (Dockerfile + compose + requirements + README)"]
    S6 --> Export["Optional Disk Export to output/<project_name>/"]
```

### Core Engineering Design Patterns
1. **Blackboard Pattern (`models/state.py`)**: Every agent subclasses `BaseAgent` (`models/agents/base.py`), reads from `ProjectState`, writes its artifacts cleanly, and appends structured audit events via `self.log_step(...)` into `state["history"]`.
2. **Closed-Loop Self-Correction (`models/orchestrator.py`)**: After `AgentDeveloppeur` writes `main.py`, both `AgentTesteur` and `AgentSecurite` inspect it. If either `test_results["exit_code"] != 0` or `security_audit["is_secure"] is not True`, `retry_count` increments (`<= max_retries`, default `3`) and `AgentDeveloppeur` re-runs with `state["errors"]` diagnostics before UI/DevOps ever execute.
3. **Real Subprocess Verification**: `AgentTesteur` never guesses or mocks test results via `ast.parse()`; it writes `main.py` and `test_main.py` to an isolated `TemporaryDirectory` and runs `python -m pytest`.

---

## 3. Complete Repository Structure & File Responsibilities

| Path | Responsibility | Key Modules, Classes & Endpoints |
| :--- | :--- | :--- |
| `app/main.py` | FastAPI API & Studio entrypoint (`:8000`) | CORS middleware, `/health`, includes `project_router`, serves `app/static/` at `/` |
| `app/routers/project_router.py` | Orchestration REST API | `GET /api/projects/samples`, `POST /api/projects/generate` (`GenerationRequest` -> `GenerationResponse`) |
| `app/static/` | Web Workbench UI | `index.html`, Vanilla `styles.css`, `app.js` (6-node DAG visualizer, live `iframe` preview, code tabs, audit log) |
| `ui/app.py` | 2-Tab Streamlit Cockpit (`:8501`) | Tab 1: Software Factory (`sample_requests.json` presets, retry slider); Tab 2: Active Learning & Benchmark |
| `models/state.py` | Blackboard state definition | `ProjectState` (`project_id`, `project_name`, `user_prompt`, `stage`, `cadrage`, `modele`, `api_code`, `test_code`, `test_results`, `security_audit`, `interface_code`, `devops_config`, `retry_count`, `max_retries`, `history`, `errors`) |
| `models/orchestrator.py` | 6-Stage pipeline manager | `MultiAgentOrchestrator.run()`, `save_artifacts_to_disk()` |
| `models/classifier.py` | 4-Head Scikit-Learn classifier | `SoftwareClassifierModel`, `EntityCentroidMatcher`, `KNOWN_CAPABILITIES`, `DEFAULT_ENTITY_LEXICON` |
| `models/nlp_engine.py` | Bilingual NLP extraction & fallback | `normalize_text()`, `extract_brand_name_from_prompt()`, `extract_entities_from_prompt()`, `detect_domain_from_prompt()`, `detect_project_type()` |
| `models/domain_profiles.py` | 3NF SQL schemas & rich seed records | `get_domain_sql_profile()`, `get_domain_seed_items()` |
| `models/auto_learner.py` | Continuous evaluation & safe retraining | `AutoLearningEngine`, `PromptSample`, `EvaluationResult` |
| `models/software_model.joblib` | Trained serialized 4-head model | Loaded by `AgentAnalyste` at initialization |
| `models/agents/analyste.py` | Stage 1 — Cadrage & Routing | `AgentAnalyste` (ML routing, domain arbitration, brand/entity resolution, PRD markdown) |
| `models/agents/architecte.py` | Stage 2 — Technical Modeling | `AgentArchitecte` (entity attribute mapping + capability-filtered REST endpoints) |
| `models/agents/developpeur.py` | Stage 3 — Composable Backend Synthesis | `AgentDeveloppeur` (12 specialized/CRUD code generators, AST evaluator, SQLite `?`, OWASP middleware) |
| `models/agents/testeur.py` | Stage 4a — Real Pytest Runner | `AgentTesteur` (`test_main.py` generation + `_run_pytest_subprocess`) |
| `models/agents/securite.py` | Stage 4b — Static AST Security Audit | `AgentSecurite`, `SQLInjectionVisitor`, `TypingComplianceVisitor` |
| `models/agents/interface_ui.py` | Stage 5 — Frontend & Streamlit UI | `AgentInterfaceUI` (`public/index.html`, `public/styles.css`, `public/app.js`, `ui_app.py`) |
| `models/agents/devops.py` | Stage 6 — Docker Packaging | `AgentDevOps` (`Dockerfile`, `docker-compose.yml`, `requirements.txt`, `README.md`) |
| `scripts/` | Dataset, training & CLI automation | `generate_offline_dataset.py`, `generate_gemini_dataset.py`, `train.py`, `auto_learning_loop.py`, `check_setup.py`, `setup.ps1` |
| `data/` | Multi-source corpora & holdout | `sample/`, `external/`, `eval/holdout_prompts.json`, `active_learning_history.json`, `sample_requests.json` |
| `tests/` | Automated test suite (93 tests) | `test_archetypes.py`, `test_cadrage.py`, `test_environment.py`, `test_model.py`, `test_orchestrator.py`, `test_securite.py`, `test_training_and_capabilities.py` |
| `V1-_TP_ML_projet_etudiant (1).ipynb` | Separate academic notebook | External TP notebook (kept untouched, independent of Studio) |

---

## 4. Deep Dive: How the ML Training Pipeline Works & Why It Was Engineered This Way

This is one of the strongest technical parts to explain to your teacher.

### 4.1 Why Standard Naive ML Training Fails (The Problems We Solved)
If you simply duplicate training samples, mix QA trivia questions with SQL design prompts, and split randomly with `StratifiedKFold`, four hidden flaws happen:
1. **Validation Leakage (`StratifiedKFold` + duplicated rows)**: Putting paraphrases or literal copies in both train and validation folds inflates CV scores (~99%) while the model actually memorizes phrasing instead of learning semantics.
2. **Dataset Pollution**: External datasets like Spider contain raw English trivia questions (*"How many singers do we have?"*) that have zero SQL intent, and OpenAI HumanEval prompts contain Python `>>>` doctests that distort text classifiers.
3. **Rule Overrides & Ignored Predictions**: Earlier versions had greedy regex/keyword vetoes in `analyste.py` and `nlp_engine.py` that overrode ML predictions even when the model was right, while `AgentDeveloppeur` and `AgentInterfaceUI` ignored predicted sub-capabilities.
4. **Destructive Active Retraining**: Retraining on every runtime failure (even syntax/API errors) without deduplication or holdout checking could degrade the model on other categories.

### 4.2 Step-by-Step Training Pipeline (`scripts/generate_offline_dataset.py` & `scripts/train.py`)

#### Step 1 — Balanced Bilingual Corpus Generation (`scripts/generate_offline_dataset.py`)
`STEM_BANK` defines structured stems for **all 12 software archetypes**, paired with French (`FR_WRAPPERS`) and English (`EN_WRAPPERS`) natural phrasings:
- Each stem family carries an explicit **`core_group`** identifier (e.g., `WEB_SHOWCASE:showcase_education`, `INTERACTIVE_CALCULATOR:unit_tip_converter`) so every paraphrase stays bound to its semantic root.
- `infer_capabilities_and_security()` automatically derives multi-label capabilities (e.g., `has_unit_converter`, `has_loan_amortization`, `has_video_media`, `has_sqlite_persistence`, `has_auth_security`, `has_contact_form`) and `security_tier` (`high_security_owasp` vs. `standard_owasp`).
- `_load_holdout_norms()` reads `data/eval/holdout_prompts.json` and **strictly skips** any generated prompt matching a holdout prompt. This produces **1,541** structured cases in `data/sample/comprehensive_offline_cases.json`.

#### Step 2 — Multi-Source Aggregation, Weighting & Zero-Leakage Deduplication (`load_all_datasets` in `scripts/train.py`)
`train.py` aggregates **10 distinct data sources**, normalizing every prompt via `_normalize_key()` (Unicode NFKD accent removal, lowercase, whitespace collapse) and enforcing **two strict guarantees**:
1. **Zero Holdout Overlap**: Any record whose `_normalize_key()` matches `data/eval/holdout_prompts.json` (`271` prompts) is immediately discarded.
2. **`sample_weight` Instead of Physical Duplication**: Instead of duplicating priority rows (`3×` or `15×`), every unique prompt appears **once** in memory and receives a scalar `weight` (when duplicates exist across files, the higher-priority `weight` wins and capabilities are merged via set union):

| Source | Weight | Volume / Processing Logic | Target Head(s) |
| :--- | :---: | :--- | :--- |
| `active_learning_samples.json` + extra cycles | `4.0` | Corrected edge cases from active learning | All 4 Heads |
| `software_prompts.json` + curated bilingual cases | `3.0` | Academic priority benchmarks & FR/EN core prompts | All 4 Heads |
| `gemini_generated_cases.json` | `2.0` | **146** diverse synthetic Gemini prompts | All 4 Heads |
| `comprehensive_offline_cases.json` | `1.0` | **1,541** structured FR/EN multi-domain cases | All 4 Heads |
| `spider_tables_schemas.json` | `0.8` | **166** 3NF database schemas synthesized from real Spider `table_names_original` (`db_id`) | `SQL_RELATIONAL` (`has_sqlite_persistence`) |
| `endpoints_userstories.csv` | `0.8` | **94** user stories loaded cleanly with `utf-8-sig` | `REST_API_CRUD` |
| `spider_sql_queries.json` (filtered) | `0.7` | Keeps **only** prompts mentioning `sql`, `sqlite`, `schema`, `3nf`, `foreign key`, `sql query` (raw trivia discarded -> `0` kept if non-SQL) | `SQL_RELATIONAL` |
| `mbpp_algorithms.jsonl` | `0.6` | **974** Google Research Python problems (`core_group = mbpp:<id>`) | `ALGO_COMPUTE` |
| `humaneval_algorithms.jsonl` | `0.6` | **164** OpenAI problems after `_clean_humaneval_docstring()` strips doctests `>>>` | `ALGO_COMPUTE` |
| `fnfc_requirements.csv` + project prompts | `0.7` / `2.5` / `1.2` | **9,923** bilingual security items (`SE` -> `high_security_owasp`; project security prompts weighted `2.5`) | Head 3b (`security_pipeline`) |

After deduplication and domain canonicalization (`canonicalize_domain()` maps noisy/legacy domain labels into ~30 canonical business domains), the final training set contains **3,140 unique prompts grouped into 1,683 root groups (`core_group`)**.

#### Step 3 — Hybrid Word + Character TF-IDF Features (`_build_hybrid_feature_extractor`)
Every classifier head vectorizes text using a Scikit-Learn `FeatureUnion`:
- **Word Analyzer**: `TfidfVectorizer(analyzer="word", ngram_range=(1, 3), sublinear_tf=True, max_features=25000, min_df=2, strip_accents="unicode", lowercase=True)` -> captures single words, bigrams (*"coffee shop"*), and trigrams (*"convertisseur d argent"*, *"tableau d amortissement"*).
- **Character Boundary Analyzer**: `TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True, max_features=25000, min_df=2, strip_accents="unicode", lowercase=True)` -> captures subword roots inside word boundaries, making predictions resilient to typos (*"calcutrice"* vs *"calculatrice"*), French/English inflection, and short queries.
- **Why `sublinear_tf=True`?** Applies `1 + log(tf)` damping so repeated keywords do not dominate document length.

#### Step 4 — Grouped Cross-Validation Without Leakage (`StratifiedGroupKFold(5)`)
`_cross_validate_grouped()` splits data across **5 folds** using **`StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)`** keyed on `core_group` while preserving class distribution (`task_types`) and passing `sample_weight` at fit time:
- Paraphrases generated from the same stem share a `core_group`, so **if one paraphrase is in validation, none of its siblings can appear in training**.
- Two candidate architectures compete objectively by Macro-F1:
  - **Candidate 1 (Baseline)**: `Word(1,2) + Char(3,4) + LogisticRegression(C=2.0)` -> **98.24% Acc (±1.86%)**, **96.96% Macro-F1** (`11.72s`).
  - **Candidate 2 (Calibrated Ensemble Champion)**: `Word(1,3) + Char(3,5) + Voting(LR + CalibratedLinearSVC + ComplementNB)` -> **98.45% Acc (±1.34%)**, **97.49% Macro-F1** (`26.11s`).

#### Step 5 — Training the 4-Head Champion Model (`SoftwareClassifierModel` in `models/classifier.py`)
Once Candidate 2 wins, `SoftwareClassifierModel` trains all **4 specialized heads** on the full `3,140`-prompt corpus and serializes to `models/software_model.joblib`:

1. **Head 1 (`task_pipeline` — 12 Archetypes)**:
   Soft `VotingClassifier` combining calibrated probability estimates from:
   - `LogisticRegression(C=3.0, max_iter=800, class_weight="balanced")` (**weight `2.0`**)
   - `CalibratedClassifierCV(LinearSVC(C=1.5, class_weight="balanced"), cv=3, method="sigmoid")` (**weight `2.0`**) — Platt scaling converts raw SVM margins into well-calibrated probabilities!
   - `ComplementNB(alpha=0.1)` (**weight `1.0`**) — excels on imbalanced text distributions.
   *(Routes into: `ALGO_COMPUTE`, `SQL_RELATIONAL`, `DATASET_ANALYZER`, `INTERACTIVE_CALCULATOR`, `INTERACTIVE_TODO`, `PHOTO_CAROUSEL`, `WEATHER_DASHBOARD`, `COUNTDOWN_POMODORO`, `ECOMMERCE_CATALOG`, `QUIZ_APP`, `WEB_SHOWCASE`, `REST_API_CRUD`.)*

2. **Head 2 (`domain_pipeline` — ~30 Fine Business Domains)**:
   `VotingClassifier(voting="soft", weights=[1.5, 2.0])` uniting `LogisticRegression(C=3.0)` and `CalibratedClassifierCV(LinearSVC(C=1.5), cv=3)` across business domains such as *Système d'Information Universitaire*, *Santé & Soins Médicaux*, *Cybersécurité & Authentification*, *Commerce & Artisanat Alimentaire*, *Restauration & Gastronomie*, *Banque & Finances*, *Culture & Gestion de Bibliothèque*, etc.

3. **Head 3a (`capability_pipeline`) & Head 3b (`security_pipeline`)**:
   - **Head 3a**: `MultiLabelBinarizer(classes=KNOWN_CAPABILITIES)` + `OneVsRestClassifier(LogisticRegression(C=3.0, class_weight="balanced"))` trained over `Word(1,2) + Char(3,5)` (`max_features=18000`). At inference, every capability with probability `>= 0.50` is enabled:
     `has_loan_amortization`, `has_bmi_metrics`, `has_unit_converter`, `has_video_media`, `has_sqlite_persistence`, `has_auth_security`, `has_charts`, `has_kanban_board`, `has_search_filter`, `has_contact_form`.
   - **Head 3b**: `LogisticRegression(C=2.5, class_weight="balanced")` over `Word(1,2) + Char(3,4)` classifying `standard_owasp` vs. `high_security_owasp`.

4. **Head 4 (`EntityCentroidMatcher`)**:
   Builds a TF-IDF matrix (`Word(1,2) + Char(3,5)`) over `DEFAULT_ENTITY_LEXICON` (25 reference entities such as `Livre`, `Etudiant`, `Animal`, `Depense`, `Medicament`, `InterventionMecanique`, `DossierJuridique`) and returns the closest entity if cosine similarity `>= 0.22`.

#### Step 6 — Out-of-Sample Holdout Benchmark (`evaluate_holdout`)
Evaluates both raw ML predictions and end-to-end `AgentAnalyste` routing on **`271` completely unseen prompts** (`data/eval/holdout_prompts.json`):
- **Head 1 (Task Archetype)**: **100.00%** Accuracy / **100.00%** Macro-F1
- **`AgentAnalyste` End-to-End Routing**: **100.00%**
- **Head 2 (Fine Business Domain)**: **98.15%**
- **Head 3a (Capabilities Macro-F1)**: **88.55%**
- **Head 3b (OWASP Security)**: **98.52%**

---

## 5. Exact Runtime Logic: Inside Each Agent & Concrete Traces

### 5.1 Hybrid Decision Logic in `AgentAnalyste` (`models/agents/analyste.py`)
1. **Archetype Arbitration**: Runs `self.model.predict(prompt)`. If `confidence >= 0.55` (`ML_CONFIDENCE_THRESHOLD`), `routing_source = "ml_primary"` and Head 1 governs directly; otherwise `"nlp_fallback"` invokes `detect_project_type()`.
2. **Domain Arbitration**:
   - Specialized archetypes (`ALGO_COMPUTE`, `SQL_RELATIONAL`, `DATASET_ANALYZER`, `INTERACTIVE_CALCULATOR`, `INTERACTIVE_TODO`, `PHOTO_CAROUSEL`, `WEATHER_DASHBOARD`, `COUNTDOWN_POMODORO`, `ECOMMERCE_CATALOG`, `QUIZ_APP`) map deterministically via `SPECIALIZED_ARCHETYPE_DOMAINS`.
   - For general archetypes (`WEB_SHOWCASE`, `REST_API_CRUD`), a specific ML domain wins when `ml_domain_conf >= 0.72`; otherwise, explicit domain keywords from `detect_domain_from_prompt()` win so unseen vertical prompts (e.g., an engineering school website) never get hijacked by a weak ML guess.
3. **Brand, Sub-Type & Title Formatting**:
   - `extract_brand_name_from_prompt()` captures explicit brand/organization names (`nomme ensi` -> `ENSI`, `named ENSIAS` -> `ENSIAS`, `nommée Sourire Plus` -> `Sourire Plus`, `called Atlas Coffee` -> `Atlas Coffee`).
   - Inside `is_calculator`, `has_unit_converter` + currency keywords produce `"Convertisseur de Devises & Change Multi-Monnaies"` and tailored currency specs instead of keypad boilerplate.
   - `clean_slug` strips accents via `normalize_text(titre)` before generating `state["project_name"]` so default placeholders (`"site-web-moderne"`, `"Application Intelligente"`) cleanly update to domain slugs.

### 5.2 Concrete End-to-End Trace Examples

#### Trace A: `"Créer un site web pour une ecole nomme ensi"`
1. **Stage 1 (`AgentAnalyste`)**: Head 1 -> `WEB_SHOWCASE`; NLP + ML Domain -> `"Système d'Information Universitaire"`; `extract_brand_name_from_prompt` -> `"ENSI"`; Entity -> `Ecole`; Capability -> `has_contact_form`; Title -> `"École ENSI — Formations & Campus"`.
2. **Stage 2 (`AgentArchitecte`)**: Plans `/`, `POST /api/v1/contact`, `GET /api/v1/contact` (plus `/api/v1/ecoles` seeded backend inside `developpeur.py`).
3. **Stage 3 (`AgentDeveloppeur`)**: Calls `_generate_website_backend(..., brand_name="ENSI")` -> `get_domain_seed_items()` detects education domain & `"ENSI"` -> seeds 3 realistic programs (*"Cycle Ingénieur & Sciences du Numérique — ENSI"*, *"Bachelor Développement Web, Data & Cloud — ENSI"*, *"Vie de Campus, Laboratoires & International (ENSI)"*).
4. **Stage 4 (`AgentTesteur` + `AgentSecurite`)**: Writes isolated temp files, runs `python -m pytest`, passes `4/4`, `AgentSecurite` approves with `owasp_score = 100`.
5. **Stage 5 (`AgentInterfaceUI`)**: `_generate_website_html` adapts hero icon (`🎓`), CTA (*"Explorer les Formations"*), heading (*"Nos Formations & Pôles Académiques"*), and contact section (*"Admissions, Brochures & Contact"*).
6. **Stage 6 (`AgentDevOps`)**: Generates `Dockerfile`, `docker-compose.yml`, `requirements.txt`, `README.md`.

#### Trace B: `"fais un convertisseur d'argent"`
1. **Stage 1 (`AgentAnalyste`)**: Head 1 -> `INTERACTIVE_CALCULATOR` (`84.4%` confidence); Head 3a -> `has_unit_converter`; Currency detector -> `is_currency_conv = True`; Title -> `"Convertisseur de Devises & Change Multi-Monnaies"`; PRD perimeter & acceptance criteria specifically target `/api/v1/calculatrice/convertir` and 7 currencies.
2. **Stage 2 (`AgentArchitecte`)**: Plans `/api/v1/calculatrice/calculer`, `/historique`, `/items`, and conditionally adds `POST /api/v1/calculatrice/convertir`.
3. **Stage 3 (`AgentDeveloppeur`)**: Synthesizes `_CURRENCY_CODES = ("eur", "usd", "mad", "gbp", "chf", "cad", "jpy")` + physical units + AST-safe math evaluator (`_eval_ast_node`, zero `eval()`). Rejects incompatible cross-category conversions (e.g., `eur -> km`) with HTTP `400`.
4. **Stage 4 (`AgentTesteur` + `AgentSecurite`)**: Generates and executes `test_unit_converter_endpoint` + health/calc tests via real `subprocess pytest`; `AgentSecurite` passes `100/100`.
5. **Stage 5 (`AgentInterfaceUI`)**: Places `<section class="card" id="converter_card">` **first above the fold** with `EUR -> USD` defaults, 4 preset pills (`100 EUR -> USD / MAD`), `⇄` swap button, auto-convert on load/input, indicative rate display, and puts the auxiliary arithmetic keypad inside a collapsible `<details>` block below.

#### Trace C: `"Application CRUD sécurisée de gestion des candidatures RH avec contrôle d'accès par token"`
1. Head 1 -> `REST_API_CRUD`; Head 2 -> `"Ressources Humaines & Recrutement"`; Head 3a -> `has_sqlite_persistence`, `has_auth_security`; Head 3b -> `high_security_owasp`.
2. `AgentDeveloppeur` generates persistent SQLite `?` parameterized queries (`DB_PATH`), HTTP security-headers middleware (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`), and `require_api_auth` validating `X-API-Key` from `os.environ.get("APP_API_KEY")`.
3. `AgentTesteur` tests `401 Unauthorized` without valid key + header presence; `AgentSecurite` runs `SQLInjectionVisitor`, `check_hardcoded_secrets`, and `check_pydantic_validation` (`owasp_score = 100`).

---

## 6. Continuous Active Learning (`models/auto_learner.py`)

`AutoLearningEngine` prevents silent drift and avoids naive self-poisoning:
1. **`generate_prompt()`**: Samples templates balanced across all **12 archetypes** (`synthetic`) or queries Google Gemini Flash (`gemini` mode via `GEMINI_API_KEY` / `GOOGLE_API_KEY`).
2. **`evaluate_studio_run()`**: Computes an alignment score from `0.0` to `1.0`:
   $$\text{alignment\_score} = 0.50 \cdot \mathbb{I}(\text{archetype\_match}) + 0.25 \cdot \mathbb{I}(\text{pytest} == \text{PASS}) + 0.25 \cdot \mathbb{I}(\text{owasp} == 100) - 0.40 \cdot \mathbb{I}(\text{entity\_hallucination})$$
   It also computes strict `domain_match` independently.
3. **`retrain_if_needed()`**: Triggers retraining **only** when there is an ML diagnosis gap (`not archetype_match or not domain_match or confidence < 0.55`). It excludes holdout prompts, deduplicates into `data/sample/active_learning_samples.json`, retrains using the exact `(1, 3)` feature config and `sample_weight`, and runs a **Holdout Non-Regression Rollback Guard**: if either `model_acc` or `model_f1` drops vs. the existing model on `holdout_prompts.json`, the candidate is discarded!

---

## 7. Automated Test Suite Verification (93 Tests)

Running `python -m pytest -v` executes 7 test modules (**93 passed, 1 Starlette deprecation warning in 206.08s**):
- `tests/test_archetypes.py`: End-to-end generation, code signatures, and execution checks across archetypes (`dataset_analyzer`, `calculator`, `todo`, `photo_carousel`, `video_carousel`, `weather_dashboard`, `pomodoro_timer`, `ecommerce_catalog`, `quiz_app`, `sql_relational`, `algo_compute`, `api_crud`, `finance_budget`, `notes_markdown`, `habit_tracker`).
- `tests/test_training_and_capabilities.py`: Zero train/holdout leakage verification across all 12 archetypes, ML routing authority vs. heuristic override tests, real subprocess `AgentTesteur` runtime failure catching, capability code/UI differentiation, SQLite file persistence across connections, OWASP header/token enforcement, `AutoLearningEngine` rollback guard, `"Créer un site web pour une ecole nomme ensi"` vertical showcase tests, and `"fais un convertisseur d'argent"` primary-layout test.
- `tests/test_securite.py`: Direct AST visitor tests for f-string, `%`, `.format()`, binary `+`, augmented `+=`, missing `?` parameters, static typing, hardcoded secrets, and Pydantic validation.
- `tests/test_model.py`, `tests/test_orchestrator.py`, `tests/test_cadrage.py`, `tests/test_environment.py`: Artifact loading, pipeline wiring, TP1 framing docs, `.gitignore`, and dependency checks.

---

## 8. Commands & Oral Defense Checklist

```powershell
# 1. Verify environment & regenerate training corpus
python scripts/check_setup.py
python scripts/generate_offline_dataset.py

# 2. Train 4-head model with StratifiedGroupKFold(5) & Holdout Eval
python scripts/train.py

# 3. Run full 93-test suite (includes real subprocess pytest)
python -m pytest -v

# 4. Run live Web Studio (:8000) & Streamlit UI (:8501)
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
python -m streamlit run ui/app.py --server.port 8501

# 5. Run autonomous CLI active learning
python scripts/auto_learning_loop.py --iterations 5
```

### Key Questions Your Teacher May Ask (And How to Answer Clearly)
1. **Why build a local 4-Head Scikit-Learn model instead of calling an LLM API at runtime?**
   - Local inference takes milliseconds, costs zero tokens, works offline, and produces calibrated probabilities we can rigorously cross-validate (`98.45%` grouped CV) and audit (`100.00%` holdout task accuracy), while Gemini can still be used offline (`generate_gemini_dataset.py` / `auto_learner.py`) to synthesize training data.
2. **How did you fix "training didn't improve results"?**
   - We eliminated CV row-duplication leakage by switching to `sample_weight` + `StratifiedGroupKFold(5)` on `core_group`, built a strict `271`-prompt unseen holdout, removed greedy post-ML vetoes in `AgentAnalyste`, wired Heads 2/3a/3b into `AgentArchitecte`/`AgentDeveloppeur`/`AgentInterfaceUI`, and replaced simulated AST testing with real `subprocess pytest`.
3. **Why combine `Word(1,3)` and `Char_wb(3,5)` in TF-IDF?**
   - Word n-grams capture exact multi-word technical concepts (*"tableau d amortissement"*, *"coffee shop"*), while character n-grams inside word boundaries generalize across French/English morphological variations and user typos (*"calcutrice"*).
4. **How do you prevent SQL injection or `eval()` vulnerabilities in generated apps?**
   - Arithmetic expressions go through a custom AST evaluator (`_eval_ast_node`) rather than `eval()`, SQLite queries use parameterized `?` tuples, and `AgentSecurite` runs `SQLInjectionVisitor` on the generated Python AST to reject f-strings/`%`/`.format()`/`+`/`+=`.
