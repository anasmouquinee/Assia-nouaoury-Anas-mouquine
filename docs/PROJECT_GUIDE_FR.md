# Multi-Agent Software Development Studio (`multiagent-software`) — Guide Technique Approfondi & Soutenance (Français)

> **Cadre académique :** Cours *Développement et déploiement d'applications intelligentes* (TP1 à TP6) — Prof. A. Larhlimi  
> **Auteur :** Anas M  
> **Dépôt :** `C:\Users\anasm\Documents\ai-dev\multiagent-software`

---

## 1. Résumé Exécutif (Pitch de Soutenance en 60 Secondes)

Le projet **Multi-Agent Software Development Studio** est une **usine logicielle autonome pilotée par IA** écrite en Python. À partir d'une simple phrase en français ou en anglais (ex. : *« Créer un site web pour une ecole nomme ensi »*, *« fais un convertisseur d'argent »* ou *« Application CRUD sécurisée de gestion des candidatures RH avec contrôle d'accès par token »*), une chaîne de **6 agents spécialisés** collabore autour d'un état partagé (`ProjectState`, patron *Blackboard*) pour livrer :

1. Un **cahier des charges fonctionnel (PRD)** complet (`docs/cadrage/SPEC.md`),
2. Des **schémas d'entités Pydantic v2** et contrats d'API REST typés,
3. Un **backend FastAPI exécutable** (`app/main.py`) doté d'un évaluateur mathématique AST sans `eval()`, de persistance SQLite paramétrée, de graines métier réalistes et d'une sécurité OWASP par clé API (`X-API-Key`) si requise,
4. Une **suite de tests `pytest` générée et réellement exécutée** en sous-processus isolé,
5. Un **audit statique de sécurité AST** (`OWASP Top 10` : injections SQL, secrets en dur, typage, Pydantic),
6. Une **interface web responsive HTML5 + Vanilla CSS + JavaScript** (et son tableau de bord compagnon Streamlit `ui_app.py`),
7. Des fichiers de **conteneurisation prêts pour la production** (`Dockerfile`, `docker-compose.yml`, `requirements.txt`, `README.md`).

Contrairement aux démos dépendant d'appels LLM cloud coûteux à chaque requête, notre usine embarque **son propre modèle ML local Scikit-Learn à 4 têtes** (`models/software_model.joblib`), combiné à un moteur **NLP bilingue** (`models/nlp_engine.py`), des générateurs composables par capacités et une **boucle de rétroaction fermée** qui renvoie automatiquement le code défaillant ou vulnérable au Développeur.

---

## 2. Architecture Globale & Orchestration en Boucle Fermée

```mermaid
flowchart TD
    User["Prompt Utilisateur (FR / EN) + Nom Projet optionnel"] --> UI["Studio Web FastAPI (:8000) ou Streamlit (:8501)"]
    UI --> Orch["MultiAgentOrchestrator (models/orchestrator.py)"]
    Orch --> State[("Blackboard Partagé : ProjectState TypedDict")]

    Orch --> S1["Étape 1 : AgentAnalyste (Cadrage / PRD)"]
    S1 --> ML["Modèle ML Local 4 Têtes Scikit-Learn + Moteur NLP"]
    ML --> S1

    S1 --> S2["Étape 2 : AgentArchitecte (Entités & Contrats REST)"]
    S2 --> S3["Étape 3 : AgentDeveloppeur (FastAPI + SQLite + Graines Métier)"]
    S3 --> S4A["Étape 4a : AgentTesteur (Subprocess pytest isolé réel)"]
    S4A --> S4B["Étape 4b : AgentSecurite (Audit AST & OWASP)"]

    S4B --> Gate{"test_results.exit_code == 0 ET security_audit.is_secure == True ?"}
    Gate -- "Non & retry_count <= max_retries (défaut 3)" --> S3
    Gate -- "Non & tentatives épuisées" --> Fail["stage = 'failed' (arrêt diagnostiqué)"]
    Gate -- "Oui" --> S5["Étape 5 : AgentInterfaceUI (HTML5 + Vanilla CSS + JS + Streamlit)"]
    S5 --> S6["Étape 6 : AgentDevOps (Dockerfile + compose + requirements + README)"]
    S6 --> Export["Export disque optionnel dans output/<project_name>/"]
```

### Mécanismes Clés d'Architecture
1. **Blackboard / État Partagé (`models/state.py`)** : Chaque agent hérite de `BaseAgent` (`models/agents/base.py`), lit `ProjectState`, écrit ses livrables et trace ses actions horodatées dans `state["history"]` via `self.log_step()`.
2. **Boucle Arrière de Rétroaction (`models/orchestrator.py`)** : Si `test_results["exit_code"] != 0` ou `security_audit["is_secure"] is not True`, `retry_count` s'incrémente (`<= max_retries`) et `AgentDeveloppeur` est ré-exécuté avec les diagnostics de `state["errors"]`.
3. **Vérification Réelle Sans Simulation** : `AgentTesteur` ne se contente pas d'un `ast.parse()` ; il écrit `main.py` et `test_main.py` dans un répertoire temporaire et exécute réellement `python -m pytest`.

---

## 3. Cartographie Complète des Fichiers du Projet

| Chemin | Rôle | Classes / Fonctions / Endpoints Clés |
| :--- | :--- | :--- |
| `app/main.py` | Point d'entrée FastAPI & Studio Web (`:8000`) | CORS, `/health`, `project_router`, montage statique `app/static/` sur `/` |
| `app/routers/project_router.py` | API REST d'orchestration | `GET /api/projects/samples`, `POST /api/projects/generate` (`GenerationRequest` -> `GenerationResponse`) |
| `app/static/` | Workbench Web sombre | `index.html`, Vanilla `styles.css`, `app.js` (DAG 6 étapes, prévisualisation `iframe`, onglets code, timeline) |
| `ui/app.py` | Cockpit Streamlit 2 onglets (`:8501`) | Onglet 1 : Usine Multi-Agents (`sample_requests.json`, slider retries) ; Onglet 2 : Auto-Apprentissage |
| `models/state.py` | Contrat Blackboard | `ProjectState` (`cadrage`, `modele`, `api_code`, `test_code`, `test_results`, `security_audit`, `interface_code`, `devops_config`, `retry_count`, `history`, `errors`) |
| `models/orchestrator.py` | Orchestrateur 6 étapes | `MultiAgentOrchestrator.run()`, `save_artifacts_to_disk()` |
| `models/classifier.py` | Classifieur ML 4 têtes | `SoftwareClassifierModel`, `EntityCentroidMatcher`, `KNOWN_CAPABILITIES`, `DEFAULT_ENTITY_LEXICON` |
| `models/nlp_engine.py` | Extracteurs & repli NLP bilingue | `normalize_text()`, `extract_brand_name_from_prompt()`, `extract_entities_from_prompt()`, `detect_domain_from_prompt()`, `detect_project_type()` |
| `models/domain_profiles.py` | Schémas SQL 3NF & données métier | `get_domain_sql_profile()`, `get_domain_seed_items()` |
| `models/auto_learner.py` | Boucle d'apprentissage continu | `AutoLearningEngine`, `PromptSample`, `EvaluationResult` |
| `models/software_model.joblib` | Modèle ML entraîné sérialisé | Chargé à l'initialisation par `AgentAnalyste` |
| `models/agents/analyste.py` | Étape 1 — Cadrage & Routage | `AgentAnalyste` (routage ML, arbitrage domaine, marque, titre/slug, PRD `markdown_spec`) |
| `models/agents/architecte.py` | Étape 2 — Architecture Technique | `AgentArchitecte` (modélisation d'entités + routes ciblées selon capacités) |
| `models/agents/developpeur.py` | Étape 3 — Synthèse Backend FastAPI | `AgentDeveloppeur` (12 archétypes, AST math safe, SQLite `?`, middleware OWASP `X-API-Key`) |
| `models/agents/testeur.py` | Étape 4a — Tests Pytest réels | `AgentTesteur` (génère `test_main.py` + `_run_pytest_subprocess`) |
| `models/agents/securite.py` | Étape 4b — Audit Statique AST OWASP | `AgentSecurite`, `SQLInjectionVisitor`, `TypingComplianceVisitor` |
| `models/agents/interface_ui.py` | Étape 5 — Frontend Web & Streamlit | `AgentInterfaceUI` (`public/index.html`, `public/styles.css`, `public/app.js`, `ui_app.py`) |
| `models/agents/devops.py` | Étape 6 — Empaquetage Docker | `AgentDevOps` (`Dockerfile`, `docker-compose.yml`, `requirements.txt`, `README.md`) |
| `scripts/` | Corpus, entraînement & diagnostics | `generate_offline_dataset.py`, `generate_gemini_dataset.py`, `train.py`, `auto_learning_loop.py`, `check_setup.py`, `setup.ps1` |
| `data/` | Jeux de données & évaluation | `sample/`, `external/`, `eval/holdout_prompts.json`, `active_learning_history.json`, `sample_requests.json` |
| `tests/` | Suite de tests automatisés (93 tests) | `test_archetypes.py`, `test_cadrage.py`, `test_environment.py`, `test_model.py`, `test_orchestrator.py`, `test_securite.py`, `test_training_and_capabilities.py` |
| `V1-_TP_ML_projet_etudiant (1).ipynb` | Notebook étudiant séparé | Notebook TP indépendant conservé intact |

---

## 4. Fonctionnement Détaillé de l'Entraînement & Logique Scientifique (`train.py`)

C'est un point central à maîtriser pour l'oral devant le professeur.

### 4.1 Pourquoi l'Ancien Entraînement Ne Faisait Pas Progresser les Résultats (Diagnostic Initial)
Un entraînement naïf échoue pour 4 raisons méthodologiques précises que nous avons corrigées :
1. **Fuite de Validation Croisée (`StratifiedKFold` + copies physiques)** : Dupliquer physiquement les prompts (`3×`, `2×`, `15×`) avant une CV aléatoire faisait apparaître la même phrase en entraînement et en validation : le score CV montait artificiellement mais le modèle sur-apprenait au lieu de généraliser.
2. **Pollution des Données Externes** : Le dataset Spider contenait des questions trivia anglaises sans intention SQL (*« How many singers do we have? »*), et HumanEval contenait des exemples Python `>>>` polluant le classifieur textuel.
3. **Neutralisation Post-ML & Modèle Mono-Tête** : Des règles regex rigides dans `AgentAnalyste` et `nlp_engine.py` annulaient les prédictions justes du ML, tandis que `AgentDeveloppeur` et `AgentInterfaceUI` ignoraient les prédictions secondaires.
4. **Ré-entraînement Actif Risqué** : Ré-entraîner sur n'importe quel échec (même un bug de code pur) sans déduplication ni jeu de non-régression risquait de dégrader le modèle.

### 4.2 Pipeline d'Entraînement Pas à Pas (`generate_offline_dataset.py` & `train.py`)

#### Étape A — Génération Structurée Bilingue (`scripts/generate_offline_dataset.py`)
`STEM_BANK` regroupe des racines sémantiques FR/EN pour **tous les 12 archétypes**, habillées par `FR_WRAPPERS` et `EN_WRAPPERS` :
- Chaque famille reçoit un identifiant de racine **`core_group`** (ex. `WEB_SHOWCASE:showcase_education`, `INTERACTIVE_CALCULATOR:unit_tip_converter`) regroupant ses paraphrases.
- `infer_capabilities_and_security()` annote automatiquement les capacités multi-labels (`has_unit_converter`, `has_loan_amortization`, `has_video_media`, `has_sqlite_persistence`, `has_auth_security`, `has_contact_form`, etc.) et le niveau OWASP.
- `_load_holdout_norms()` exclut strictement toute phrase présente dans `data/eval/holdout_prompts.json`. Bilan : **1 541 cas diversifiés**.

#### Étape B — Agrégation Multi-Sources, Pondération & Déduplication Sans Fuite (`load_all_datasets`)
`scripts/train.py` fusionne **10 sources de données** en normalisant chaque prompt via `_normalize_key()` (suppression des accents NFKD, minuscules, espaces normalisés), avec deux règles absolues :
1. **Zéro fuite holdout** : Tout prompt présent dans `data/eval/holdout_prompts.json` (`271` prompts) est écarté avant même la mise en mémoire.
2. **`sample_weight` au lieu du clonage physique** : Chaque prompt unique n'apparaît qu'**une seule fois** avec un poids scalaire `weight` (en cas de doublon inter-sources, le poids prioritaire l'emporte et les capacités sont fusionnées par union) :

| Source | Poids (`weight`) | Rôle & Nettoyage | Tête(s) Cible(s) |
| :--- | :---: | :--- | :--- |
| `active_learning_samples.json` + cycles | `4.0` | Exemples corrigés par apprentissage actif | Toutes (4 Têtes) |
| `software_prompts.json` + cas bilingues | `3.0` | Prompts académiques prioritaires FR/EN | Toutes (4 Têtes) |
| `gemini_generated_cases.json` | `2.0` | **146** cas variés générés par Gemini Flash | Toutes (4 Têtes) |
| `comprehensive_offline_cases.json` | `1.0` | **1 541** cas structurés multi-domaines FR/EN | Toutes (4 Têtes) |
| `spider_tables_schemas.json` | `0.8` | **166** schémas 3NF synthétisés depuis les vraies tables Spider (`table_names_original`) | `SQL_RELATIONAL` |
| `endpoints_userstories.csv` | `0.8` | **94** user stories chargées en `utf-8-sig` | `REST_API_CRUD` |
| `spider_sql_queries.json` (filtré) | `0.7` | Ne conserve que les requêtes mentionnant `sql`, `sqlite`, `schema`, `3nf`, `foreign key` | `SQL_RELATIONAL` |
| `mbpp_algorithms.jsonl` | `0.6` | **974** énoncés algorithmiques Python (`core_group = mbpp:<id>`) | `ALGO_COMPUTE` |
| `humaneval_algorithms.jsonl` | `0.6` | **164** énoncés nettoyés par `_clean_humaneval_docstring()` (suppression des `>>>`) | `ALGO_COMPUTE` |
| `fnfc_requirements.csv` + corpus projet | `0.7` / `2.5` / `1.2` | **9 923** exigences de sécurité bilingues (`SE` -> `high_security_owasp`) | Tête 3b (`security_pipeline`) |

Après déduplication et alignement des domaines (`canonicalize_domain()` sur ~30 domaines métier), le corpus contient **3 140 requêtes uniques réparties sur 1 683 groupes racines (`core_group`)**.

#### Étape C — Extraction Hybride Mots + Caractères (`_build_hybrid_feature_extractor`)
Chaque texte est vectorisé par une `FeatureUnion` Scikit-Learn :
- **N-grammes de mots `(1, 3)`** (`max_features=25000`, `sublinear_tf=True`, `min_df=2`, `strip_accents="unicode"`) -> capture les mots isolés et expressions (*« convertisseur d argent »*, *« tableau d amortissement »*).
- **N-grammes de caractères intra-mots `char_wb (3, 5)`** -> rend le modèle robuste aux fautes de frappe (*« calcutrice »*), aux terminaisons FR/EN et aux requêtes très courtes (*« make a todo app »*).
- **Logique de `sublinear_tf=True`** : applique $1 + \log(\text{tf})$ afin d'atténuer l'effet de répétition brute.

#### Étape D — Sélection de Modèle par Validation Croisée Groupée `StratifiedGroupKFold(5)`
`_cross_validate_grouped()` découpe les 5 folds selon `core_group` tout en stratifiant les 12 classes et en transmettant `sample_weight` à `fit()` :
- **Aucune paraphrase d'une même racine ne peut être séparée entre train et validation.**
- Deux candidats s'affrontent sur la moyenne Macro-F1 :
  - **Candidat 1 [Baseline]** : `Word(1,2) + Char(3,4) + LogisticRegression (C=2.0)` -> **98.24% Exactitude (±1.86%)**, **96.96% Macro-F1** (`11.72s`).
  - **Candidat 2 [Champion Ensemble Calibré]** : `Word(1,3) + Char(3,5) + Voting(LR + CalibratedLinearSVC + ComplementNB)` -> **98.45% Exactitude (±1.34%)**, **97.49% Macro-F1** (`26.11s`).

#### Étape E — Entraînement des 4 Têtes du Modèle Final (`SoftwareClassifierModel` dans `models/classifier.py`)
Le champion entraîne les 4 têtes sur les `3 140` exemples uniques puis est sérialisé dans `models/software_model.joblib` :
1. **Tête 1 (`task_pipeline` — 12 Archétypes)** :
   `VotingClassifier(voting="soft")` unissant `LogisticRegression(C=3.0)` (poids `2.0`), `CalibratedClassifierCV(LinearSVC(C=1.5), method="sigmoid", cv=3)` (poids `2.0` — calibration de Platt transformant les marges SVM en probabilités fiables) et `ComplementNB(alpha=0.1)` (poids `1.0`).
2. **Tête 2 (`domain_pipeline` — ~30 Domaines Fins)** :
   `VotingClassifier(weights=[1.5, 2.0])` combinant `LogisticRegression(C=3.0)` et `CalibratedLinearSVC(C=1.5)`.
3. **Tête 3a (`capability_pipeline`) & Tête 3b (`security_pipeline`)** :
   - **Tête 3a** : `MultiLabelBinarizer(KNOWN_CAPABILITIES)` + `OneVsRestClassifier(LogisticRegression(C=3.0))` prédisant 10 capacités booléennes indépendantes dès que `score >= 0.50`.
   - **Tête 3b** : `LogisticRegression(C=2.5)` classifiant `standard_owasp` vs `high_security_owasp`.
4. **Tête 4 (`EntityCentroidMatcher`)** :
   Similarité cosinus (`Word(1,2) + Char(3,5)`, seuil `>= 0.22`) vis-à-vis de `DEFAULT_ENTITY_LEXICON` (25 prototypes d'entités métier).

#### Étape F — Benchmark Hors-Échantillon Strict (`evaluate_holdout`)
Évaluation sur **`271` prompts totalement inédits** (`data/eval/holdout_prompts.json`, 0 recouvrement avec l'entraînement) :
- **Exactitude Tête 1 (Archétype ML)** : **100.00%** (Macro-F1 : **100.00%**)
- **Exactitude `AgentAnalyste` Bout-en-Bout** : **100.00%**
- **Exactitude Tête 2 (Domaines Fins)** : **98.15%**
- **Macro-F1 Tête 3a (Capacités)** : **88.55%**
- **Exactitude Tête 3b (Sécurité OWASP)** : **98.52%**

---

## 5. Logique Interne des 6 Agents & Traces d'Exécution Concrètes

### Règles de Décision de `AgentAnalyste` (`models/agents/analyste.py`)
- **Priorité ML** : Si `confidence >= 0.55` (`ML_CONFIDENCE_THRESHOLD`), `routing_source = "ml_primary"` ; sinon repli sur `detect_project_type()` (`nlp_fallback`).
- **Arbitrage Domaine Fin** : Les 10 outils spécialisés utilisent `SPECIALIZED_ARCHETYPE_DOMAINS`. Pour `WEB_SHOWCASE` et `REST_API_CRUD`, le domaine ML l'emporte si `ml_domain_conf >= 0.72` ; sinon, un domaine explicite identifié par `detect_domain_from_prompt()` prévaut (empêchant qu'une école soit classée en boulangerie faute de marge ML suffisante).
- **Extraction de Marque & Normalisation Slug** : `extract_brand_name_from_prompt()` détecte les noms propres après *nommé / appelé / named / called* (`ENSI`, `ENSIAS`, `Sourire Plus`, `Atlas Coffee`), les injecte dans le titre et les cartes, et `normalize_text()` produit des slugs ASCII propres.

### Exemples Concrets de Bout en Bout
1. **Cas `"Créer un site web pour une ecole nomme ensi"`** :
   - `AgentAnalyste` -> `WEB_SHOWCASE`, domaine `"Système d'Information Universitaire"`, marque `"ENSI"`, entité `Ecole`, titre `"École ENSI — Formations & Campus"`.
   - `AgentDeveloppeur` -> `get_domain_seed_items()` injecte 3 formations réalistes (*Cycle Ingénieur & Sciences du Numérique — ENSI*, *Bachelor Développement Web, Data & Cloud — ENSI*, *Vie de Campus...*).
   - `AgentInterfaceUI` -> en-tête `🎓`, bouton *"Explorer les Formations"*, section *"Nos Formations & Pôles Académiques"*.
   - `AgentTesteur` (`4/4 PASS` en subprocess) + `AgentSecurite` (`100/100 OWASP`).
2. **Cas `"fais un convertisseur d'argent"`** :
   - `AgentAnalyste` -> `INTERACTIVE_CALCULATOR` (`84.4 %`), capacité `has_unit_converter`, mode devise (`Convertisseur de Devises & Change Multi-Monnaies`), PRD ciblant `/api/v1/calculatrice/convertir`.
   - `AgentDeveloppeur` -> route `/api/v1/calculatrice/convertir` supportant **7 devises** (`eur`, `usd`, `mad`, `gbp`, `chf`, `cad`, `jpy`) + unités physiques + erreur HTTP `400` si conversion hétérogène + calculateur AST sans `eval()`.
   - `AgentInterfaceUI` -> place `converter_card` **en premier au-dessus de la ligne de flottaison** (`EUR -> USD`, raccourcis `100 EUR -> USD / MAD`, bouton `⇄`, taux unitaire en direct) et replie la calculatrice auxiliaire dans `<details>`.
3. **Cas `"Application CRUD sécurisée de gestion des candidatures RH avec contrôle d'accès par token"`** :
   - `AgentDeveloppeur` génère une base SQLite persistante à requêtes paramétrées `?`, middleware d'en-têtes OWASP (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`) et garde `X-API-Key` lue depuis `APP_API_KEY`.
   - `AgentTesteur` vérifie le refus `401` sans clé valide ; `AgentSecurite` passe `SQLInjectionVisitor` et valide `100/100`.

---

## 6. Auto-Apprentissage Continu (`models/auto_learner.py`)

`AutoLearningEngine` orchestre des cycles autonomes (`synthetic` ou `gemini`) :
1. **Score d'alignement** :
   $$\text{alignment\_score} = 0.50 \cdot \text{archetype\_match} + 0.25 \cdot (\text{pytest} == \text{PASS}) + 0.25 \cdot (\text{owasp} == 100) - 0.40 \cdot \text{hallucination}$$
2. **Déclencheur ciblé** : Le ré-entraînement n'est lancé que si le ML a failli ou douté (`not archetype_match or not domain_match or confidence < 0.55`).
3. **Garde Holdout Anti-Régression** : Avant d'écraser `models/software_model.joblib`, le candidat est mesuré sur `holdout_prompts.json`. Si `model_acc` ou `model_f1` baisse, le modèle candidat est immédiatement rejeté (**rollback**).

---

## 7. Suite de Tests (93 Tests) & Commandes de Soutenance

`python -m pytest -v` exécute **7 fichiers de tests** (**93 passed, 1 warning en 206.08s**) :
`test_archetypes.py`, `test_training_and_capabilities.py`, `test_securite.py`, `test_model.py`, `test_orchestrator.py`, `test_cadrage.py`, `test_environment.py`.

```powershell
python scripts/check_setup.py                # Diagnostic complet
python scripts/generate_offline_dataset.py   # Génération corpus combinatoire (1 541 cas)
python scripts/train.py                      # CV groupée + Entraînement 4 têtes + Holdout
python -m pytest -v                          # 93 tests automatisés (vrai subprocess pytest)
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
python -m streamlit run ui/app.py --server.port 8501
```

### Questions Classiques du Jury & Réponses Précises
- **Pourquoi Scikit-Learn local plutôt qu'un appel LLM à chaque requête ?** Inférence déterministe en quelques millisecondes, hors-ligne, sans coût API, et évaluation rigoureuse (`100 %` sur 271 prompts holdout), tout en pouvant solliciter Gemini en génération de corpus (`auto_learner.py` / `generate_gemini_dataset.py`).
- **Comment avez-vous corrigé la fuite de validation croisée ?** Remplacement de la duplication physique par `sample_weight`, exclusion stricte du holdout, et `StratifiedGroupKFold(5)` groupé sur `core_group`.
- **Comment empêchez-vous les injections SQL et l'usage dangereux d'`eval()` ?** Évaluateur AST récursif restreint (`_eval_ast_node`), requêtes SQLite paramétrées `?`, et inspection statique AST complète via `SQLInjectionVisitor` dans `AgentSecurite`.
