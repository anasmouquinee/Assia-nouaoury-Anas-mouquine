# Multi-Agent Software Development Studio (`multiagent-software`) — Char7 Mfassal b Darija (b l'Alphabets)

> **L-Madda / L-Cadre :** *Développement et déploiement d'applications intelligentes* (TP1 htal TP6) — Prof. A. Larhlimi  
> **Sma7 L-Projet / Auteur :** Anas M  
> **Dossier dyal L-Projet :** `C:\Users\anasm\Documents\ai-dev\multiagent-software`

---

## 1. Chnou Howa Had L-Projet f 60 Tanya? (Kifach Tqaddmou l Prof)

**Multi-Agent Software Development Studio** howa wa7ed **l-ouzine dyal t-tatwir l-barmaji (Software Factory)** khaddama b l'Intelligence Artificielle b tariqa automatique.
L-utilisateur makaydir walou ghir kaykteb l-besoin dyalou b logha 3adiya (b l-Français wla b l-Anglais), bhal:
- *"Créer un site web pour une ecole nomme ensi"*
- *"fais un convertisseur d'argent"*
- *"Application CRUD sécurisée de gestion des candidatures RH avec contrôle d'accès par token"*

Mn be3d, **6 dyal les Agents spécialisés** kayt3awnou binathom 3la wa7ed **l-mémoire mcharka smiytha `ProjectState`** bach ykharjou lik logiciel kamel w wajed:
1. **Cahier des charges / PRD** (`docs/cadrage/SPEC.md`),
2. **Modèles Pydantic v2 w les Endpoints REST API**,
3. **Code Backend FastAPI khaddam b ssa7** (`app/main.py`) m3a base de données **SQLite**, évaluation mathématique AST sécurisée bla `eval()`, w protection OWASP (`X-API-Key`) ila kanet matlouba,
4. **Suite dyal les tests `pytest` kat-généra w kat-exécuta b ssa7** f subprocess m3zoul,
5. **Audit de sécurité statique AST** (kayqelleb 3la SQL injection OWASP A03, secrets f l-code, typing, validation Pydantic),
6. **Interface Web interactive (HTML5 + Vanilla CSS + JavaScript)** + dashboard **Streamlit** (`ui_app.py`),
7. **L-emballage Docker** (`Dockerfile`, `docker-compose.yml`, `requirements.txt`, `README.md`).

**Noqta mohimma bzaf qoddam l-Prof:** Had l-projet **makay3tamdch 3la API bhal ChatGPT wla Gemini f kol requête** bach yfhem talab dyal nnas. La, bninah b **modèle Machine Learning dyalna 100% local f Scikit-Learn (4-Head Classifier)** f `models/software_model.joblib`, m3a moteur **NLP bilingue** (`models/nlp_engine.py`), w **boucle de rétroaction (Closed-Loop Feedback)** lli katred l-code l `AgentDeveloppeur` ila ta7 chi test wla lqina chi thaghra amniya.

---

## 2. L-Architecture L-3amma w Kifach Kaydour L-Pipeline

```mermaid
flowchart TD
    User["Prompt dyal L-User (FR / EN) + Smiyt L-Projet"] --> UI["Studio Web FastAPI (:8000) wla Streamlit (:8501)"]
    UI --> Orch["MultiAgentOrchestrator (models/orchestrator.py)"]
    Orch --> State[("Blackboard Mcharka : ProjectState TypedDict")]

    Orch --> S1["Marhala 1: AgentAnalyste (Cadrage / PRD)"]
    S1 --> ML["Modèle ML Local 4-Têtes Scikit-Learn + Moteur NLP"]
    ML --> S1

    S1 --> S2["Marhala 2: AgentArchitecte (Les Entités & Endpoints)"]
    S2 --> S3["Marhala 3: AgentDeveloppeur (FastAPI + SQLite + Data)"]
    S3 --> S4A["Marhala 4a: AgentTesteur (Subprocess pytest haqiqi)"]
    S4A --> S4B["Marhala 4b: AgentSecurite (Audit AST & OWASP)"]

    S4B --> Gate{"Wach pytest najeh (exit_code == 0) W is_secure == True ?"}
    Gate -- "La w baqi retry_count <= max_retries (3)" --> S3
    Gate -- "La w salaw l-mou7awalat" --> Fail["stage = 'failed'"]
    Gate -- "Iyeh (Najeh w Amine 100%)" --> S5["Marhala 5: AgentInterfaceUI (HTML5 + Vanilla CSS + JS + Streamlit)"]
    S5 --> S6["Marhala 6: AgentDevOps (Dockerfile + compose + README)"]
    S6 --> Export["Hifd f l-disk f output/<project_name>/"]
```

### L-Mabadi2 L-Handasiya F L-Projet
- **Blackboard Pattern (`models/state.py`)**: Kolchi les agents kayhéritiw mn `BaseAgent` (`models/agents/base.py`), kayqraw mn `ProjectState`, kayktbou l-khdma dyalhom, w kayzidow kol marhala f `state["history"]` b `self.log_step()`.
- **Closed-Loop Feedback (`models/orchestrator.py`)**: Mn be3d ma `AgentDeveloppeur` kaykteb `main.py`, kaydouz 3la `AgentTesteur` w `AgentSecurite`. Ila kan `exit_code != 0` wla `is_secure != True`, `retry_count` kaytzad (`<= max_retries`, par défaut `3`), w l-orchestrator kayreje3 l-khdma l `AgentDeveloppeur` m3a `state["errors"]` bach yssala7 l-mouchkil qbel maydouz l UI w DevOps.
- **Zero Fake Tests**: `AgentTesteur` makaydwich ghir b l-hdra wla `ast.parse()`; kaykteb les fichiers f dossier temporaire w kaylanci `python -m pytest` b `subprocess.run`.

---

## 3. Kharita Kamla dyal Les Fichiers (Repository Map)

| L-Masar (Path) | Chnou Dour Dyalou | L-Fichiers w Les Classes L-Mohimmin |
| :--- | :--- | :--- |
| `app/main.py` | Serveur FastAPI w Studio Web (`:8000`) | CORS, `/health`, kayrakab `project_router`, w kay3red `app/static/` f `/` |
| `app/routers/project_router.py` | API REST dyal l-Ouzine | `GET /api/projects/samples`, `POST /api/projects/generate` |
| `app/static/` | Workbench Web dyal t-test | `index.html`, Vanilla `styles.css`, `app.js` (DAG 6 étapes, iframe preview, onglets code, audit) |
| `ui/app.py` | Interface Streamlit (`:8501`) fiha 2 onglets | Onglet 1: Usine Multi-Agents; Onglet 2: Auto-Apprentissage & Benchmark |
| `models/state.py` | Dictionnaire mcharek (Blackboard) | `ProjectState` (`cadrage`, `modele`, `api_code`, `test_code`, `test_results`, `security_audit`, `interface_code`, `devops_config`, `retry_count`, `history`, `errors`) |
| `models/orchestrator.py` | L-Maestro dyal 6 marahil | `MultiAgentOrchestrator.run()`, `save_artifacts_to_disk()` |
| `models/classifier.py` | L-Modèle ML b 4 Ryouss (4 Heads) | `SoftwareClassifierModel`, `EntityCentroidMatcher`, `KNOWN_CAPABILITIES`, `DEFAULT_ENTITY_LEXICON` |
| `models/nlp_engine.py` | Moteur NLP FR/EN | `normalize_text()`, `extract_brand_name_from_prompt()`, `extract_entities_from_prompt()`, `detect_domain_from_prompt()`, `detect_project_type()` |
| `models/domain_profiles.py` | Schémas SQL 3NF w Data haqiqiya | `get_domain_sql_profile()`, `get_domain_seed_items()` |
| `models/auto_learner.py` | Système dyal Active Learning | `AutoLearningEngine` (tawlid as2ila, score d'alignement, rollback guard) |
| `models/software_model.joblib` | L-Modèle ML m-entrainé w m-sauvegardé | Kaytcharja mn taraf `AgentAnalyste` |
| `models/agents/analyste.py` | Etape 1 — Tahlil & Cadrage | `AgentAnalyste` (routage ML, arbitrage domaine, marque, titre/slug, PRD `markdown_spec`) |
| `models/agents/architecte.py` | Etape 2 — Modélisation | `AgentArchitecte` (les entités + routes REST hasab l-archetype w l-qoudorat) |
| `models/agents/developpeur.py` | Etape 3 — Kitabat Code Backend | `AgentDeveloppeur` (12 types d'apps, AST math safe, SQLite `?`, OWASP `X-API-Key`) |
| `models/agents/testeur.py` | Etape 4a — Tests Pytest | `AgentTesteur` (kaygénéri `test_main.py` w kayrunni `pytest` f `subprocess`) |
| `models/agents/securite.py` | Etape 4b — Audit Amni AST | `AgentSecurite`, `SQLInjectionVisitor`, `TypingComplianceVisitor` |
| `models/agents/interface_ui.py` | Etape 5 — Frontend Web & Streamlit | `AgentInterfaceUI` (`public/index.html`, `styles.css`, `app.js`, `ui_app.py`) |
| `models/agents/devops.py` | Etape 6 — Docker Packaging | `AgentDevOps` (`Dockerfile`, `docker-compose.yml`, `requirements.txt`, `README.md`) |
| `scripts/` | Scripts dyal Data, Training & CLI | `generate_offline_dataset.py`, `generate_gemini_dataset.py`, `train.py`, `auto_learning_loop.py`, `check_setup.py`, `setup.ps1` |
| `data/` | Qawa3id l-bayanat w l-imtihan | `sample/`, `external/`, `eval/holdout_prompts.json`, `active_learning_history.json` |
| `tests/` | Majmou3at l-ikhtibarat (93 tests) | 7 fichiers (`test_archetypes.py`, `test_training_and_capabilities.py`, `test_securite.py`, etc.) |
| `V1-_TP_ML_projet_etudiant (1).ipynb` | Notebook dyal TP qdim | Bqa bou7dou makhssinahch, ma3andouch 3alaqa b l-bug l-jdid |

---

## 4. Kifach Darna L-Training w Chnou Howa L-Mantiq Morah (`train.py`) — B Ttafsil!

Hadi hiya ahham parti tqder tchar7ha l l-Prof bach ychouf blli l-khadma 3ilmiya w m9adda.

### 4.1 Chnou Kan L-Mouchkil Qbel? (3lach Training Makanch Kaybaddel Nnatija?)
F l-version l-qdima, training kan kayban najeh f l-log walakin f l-waqi3 makaybadelch l-khadma dyal l-application. L-asbab kano 4:
1. **Data Leakage f Cross-Validation (`StratifiedKFold` + duplication)**: Kano kaydoubliw les phrases f dataset (`3×`, `2×`, `15×`) qbel ma yqassmouh b `StratifiedKFold(5)`. Ya3ni nafs l-joumla kat-tla3 f Train w f Validation! L-score kayban `99%` walakin l-modèle ghir hafez machi fahem.
2. **Data Mwasakha mn External Datasets**: Dataset `Spider` kan fih as2ila dyal trivia b l-Anglais ma3andhom ta 3alaqa b SQL design (bhal *"How many singers do we have?"*), w `HumanEval` kan fih code w doctests `>>>` kaykhorbqu TF-IDF.
3. **Regles Heuristic Katqtel L-ML (`analyste.py` & `nlp_engine.py`)**: Wakha l-modèle ya3ti jawab ssi7 100%, kano des `if/else` qbel w mn be3d kaybadlou l-qarar dyal l-ML w kaylouhouh. W ktar mn hadchi, `AgentDeveloppeur` w `AgentInterfaceUI` makanoch kaysta3mlou les prédictions dyal l-capabilities!
4. **Active Learning Kaykhsser L-Modèle**: Kan kay3awed training 3la ay error (wakha ghir error dyal code) bla ma ychouf wach natija ta7t wla tla3t 3la chi test set m3zoul.

### 4.3 Kifach Kaykhdem L-Training Daba Marhala b Marhala (`generate_offline_dataset.py` & `train.py`)

#### Marhala A — Tawlid Dataset Mnadhem (`scripts/generate_offline_dataset.py`)
F `STEM_BANK`, 7attina des modèles dyal jomal b l-Français w l-Anglais l **12 Archetypes kamlin**, w kaddouz 3lihom `FR_WRAPPERS` w `EN_WRAPPERS` bach tnewe3 l-tariqa dyal l-hdra:
- Kol majmou3a dyal jomal mn nafs l-asl katakhod **`core_group`** wa7ed (مثلا `WEB_SHOWCASE:showcase_education`).
- La fonction `infer_capabilities_and_security()` kat3ti automatique les capacités lli f l-jomla (bhal `has_unit_converter`, `has_loan_amortization`, `has_video_media`, `has_sqlite_persistence`, `has_auth_security`, `has_contact_form`) w `security_tier`.
- `_load_holdout_norms()` katqra `data/eval/holdout_prompts.json` w **katmna3** ay jomla tchoubha tkon f dataset dyal l-training. B had tariqa kharajna **1,541 cas** nqiyin f `comprehensive_offline_cases.json`.

#### Marhala B — Jam3 10 Masadir, L-Wazn (`sample_weight`), w Naqa2 (`load_all_datasets`)
F `scripts/train.py`, kanjam3ou **10 dyal les sources**. Kol jomla kat-tnattaf b `_normalize_key()` (kanhiydou l-accents, kanreddou kolchi minuscule, w kanreglou l-espas) m3a **2 qawa3id qas7in**:
1. **Zéro Overlap m3a Holdout**: Ay jomla kayna f `data/eval/holdout_prompts.json` (`271` jomal d l-imtihan) kat-tmssah f l-blassa.
2. **`sample_weight` f blast ma ncopiew l-ligne**: Kol jomla katbqa **marra wa7da** f l-mémoire w katakhod wazn `weight` (ila t-3awdat f jooj fichiers, katbqa l-priority l-kbira w l-capabilities kaytzadou f set union):

| L-Masdar (Source) | Wazn (`weight`) | Chnou Kaydar lih | Chmen Tête |
| :--- | :---: | :--- | :--- |
| `active_learning_samples.json` | `4.0` | Les cas lli t-ssal7ou mn Active Learning | 4 Heads kamlin |
| `software_prompts.json` + curated | `3.0` | Prompts dyal l-prof w cas bilingues mohimmin | 4 Heads kamlin |
| `gemini_generated_cases.json` | `2.0` | **146** prompts t-générato mn Gemini Flash | 4 Heads kamlin |
| `comprehensive_offline_cases.json` | `1.0` | **1,541** cas FR/EN mnaww3in | 4 Heads kamlin |
| `spider_tables_schemas.json` | `0.8` | **166** schémas SQL 3NF m-sawyin mn tables haqiqiyin dyal Spider | `SQL_RELATIONAL` |
| `endpoints_userstories.csv` | `0.8` | **94** user stories m-charjyin b `utf-8-sig` | `REST_API_CRUD` |
| `spider_sql_queries.json` (filtré) | `0.7` | Kankhalliw **ghir** l-as2ila lli fihom `sql`, `sqlite`, `schema`, `3nf`, `foreign key` | `SQL_RELATIONAL` |
| `mbpp_algorithms.jsonl` | `0.6` | **974** problèmes Python dyal Google Research | `ALGO_COMPUTE` |
| `humaneval_algorithms.jsonl` | `0.6` | **164** problèmes OpenAI mnqiyin b `_clean_humaneval_docstring()` (bla `>>>`) | `ALGO_COMPUTE` |
| `fnfc_requirements.csv` + prompts | `0.7` / `2.5` / `1.2` | **9,923** jomla dyal sécurité (`SE` -> `high_security_owasp`) | Tête 3b (`security_pipeline`) |

Mn be3d déduplication w `canonicalize_domain()` (~30 domaines métier ssa7), bqaw 3andna **3,140 requêtes uniques** mfarqin 3la **1,683 groupes racines (`core_group`)**.

#### Marhala C — Extraction dyal Les Caractéristiques (`_build_hybrid_feature_extractor`)
Hna fin kayna daka2 dyal l-NLP: f blast ma nkhadmou ghir b l-kalimat bo7dhom, darna `FeatureUnion` kayjma3 jooj:
1. **`Word TF-IDF (1, 3)`** (`max_features=25000`, `sublinear_tf=True`, `min_df=2`, `strip_accents="unicode"`): kaychad kalimat (1-gram), jooj kalimat (2-gram: *"coffee shop"*), w tlata dyal l-kalimat (3-gram: *"convertisseur d argent"*).
2. **`Char_wb TF-IDF (3, 5)`**: kayqatta3 kol kalma l morceauwat dyal 3 htal 5 hrouf dakhil l-kalma.
   - **3lach hadchi wa3er?** Ila chi wa7ed ghlat f l-ktaba (bhal *"calcutrice"*) wla ktab jomla qssira bzaf (*"todo app"*), `char_wb` kay3ref b zzarba mn l-jadra dyal l-kalma blli rah bgha calculatrice wla todo list!
3. **`sublinear_tf=True`**: kaydir `1 + log(tf)` bach ila chi kalma t-3awdat 10 marrat ma t-ghettich 3la baqi l-jomla.

#### Marhala D — Ikhtiyar Ahssan Modèle b `StratifiedGroupKFold(5)` (Bla Leakage!)
`_cross_validate_grouped()` kayqassem data 3la **5 folds** b `StratifiedGroupKFold` **m-groupya b `core_group`**:
- **L-mantiq:** Kol jomla w les paraphrases dyalha 3andhom nafs `core_group`, ya3ni **mousta7il wa7da tkon f Train w khtha tkon f Validation**. Haka l-score kaykon haqiqi 100%!
- T-nafsso jooj candidats 3la Macro-F1 (m3a `sample_weight`):
  - **Candidat 1 [Baseline]**: `Word(1,2) + Char(3,4) + LogisticRegression (C=2.0)` -> **98.24% Accuracy (±1.86%)**, **96.96% Macro-F1**.
  - **Candidat 2 [Champion]**: `Word(1,3) + Char(3,5) + Voting(LR + CalibratedLinearSVC + ComplementNB)` -> **98.45% Accuracy (±1.34%)**, **97.49% Macro-F1**.

#### Marhala E — T-Tadrib dyal 4 Ryouss (The 4 Heads f `models/classifier.py`)
Candidat 2 howa lli rba7, w drabbna bih **4 dyal les têtes** f `SoftwareClassifierModel` w khazannah f `models/software_model.joblib`:

1. **Tête 1 (`task_pipeline` — 12 Archetypes)**:
   `VotingClassifier(voting="soft")` kayjma3 probabilités dyal 3 modèles:
   - `LogisticRegression(C=3.0)` (**poids `2.0`**)
   - `CalibratedClassifierCV(LinearSVC(C=1.5), cv=3, method="sigmoid")` (**poids `2.0`**) -> *Platt scaling* kay7awwel score dyal SVM l probabilité haqiqiya mn `0` l `1`.
   - `ComplementNB(alpha=0.1)` (**poids `1.0`**) -> zwin bzaf m3a les classes lli mtafawwtin f l-3adad.
   *Nnatija:* kayfrez 12 types: `ALGO_COMPUTE`, `SQL_RELATIONAL`, `DATASET_ANALYZER`, `INTERACTIVE_CALCULATOR`, `INTERACTIVE_TODO`, `PHOTO_CAROUSEL`, `WEATHER_DASHBOARD`, `COUNTDOWN_POMODORO`, `ECOMMERCE_CATALOG`, `QUIZ_APP`, `WEB_SHOWCASE`, `REST_API_CRUD`.

2. **Tête 2 (`domain_pipeline` — ~30 Domaines Métier)**:
   `VotingClassifier(weights=[1.5, 2.0])` (LogisticRegression + CalibratedLinearSVC) kay3ref l-majal b ttafsil: *Système d'Information Universitaire* (mdrassa/jamia), *Santé & Soins Médicaux* (clinique/dentaire/vétérinaire), *Cybersécurité*, *Commerce & Artisanat Alimentaire* (boulangerie), *Restauration & Gastronomie* (café/restaurant), *Banque & Finances*, *Culture & Bibliothèque*, ilakh.

3. **Tête 3a (`capability_pipeline`) & Tête 3b (`security_pipeline`)**:
   - **Tête 3a (`OneVsRestClassifier(LogisticRegression)` + `MultiLabelBinarizer`)**: kat-goul lina **chnou l-khassiyat l-idafiya** lli f talab (ila kan score `>= 0.50`) mn bin 10 capabilities (`has_unit_converter`, `has_loan_amortization`, `has_bmi_metrics`, `has_video_media`, `has_sqlite_persistence`, `has_auth_security`, `has_charts`, `has_kanban_board`, `has_search_filter`, `has_contact_form`).
   - **Tête 3b (`LogisticRegression(C=2.5)`)**: katfrez `standard_owasp` mn `high_security_owasp` (bhal JWT, token, encryption, password).

4. **Tête 4 (`EntityCentroidMatcher`)**:
   Katqaren jomla b **Cosine Similarity** (`>= 0.22`) m3a 25 entités f `DEFAULT_ENTITY_LEXICON` (`Etudiant`, `Livre`, `Animal`, `Depense`, `Medicament`, `DossierJuridique`...) bach t-3awen `AgentArchitecte` ykhtar smiya nqiya dyal l-Class.

#### Marhala F — L-Imtihan L-Kbir 3la Holdout (`data/eval/holdout_prompts.json`)
Imta7anna l-modèle 3la **271 jomla jdida 100%** ma3ammerhoum chafhom f training (`0 overlap`):
- **Tête 1 (Archetype ML):** **100.00%** (Macro-F1 **100.00%**)
- **`AgentAnalyste` End-to-End:** **100.00%**
- **Tête 2 (Domaines):** **98.15%**
- **Tête 3a (Capabilities F1):** **88.55%**
- **Tête 3b (Sécurité OWASP):** **98.52%**

---

## 5. Kifach Kaykhadmou Les 6 Agents (m3a Amtila Haqiqiya Step-by-Step)

### Mantiq dyal `AgentAnalyste` (`analyste.py`)
- **Ila kan `confidence >= 0.55`:** Kaydir tiqa f Tête 1 (`routing_source = "ml_primary"`). Qell mn `0.55`, kayrja3 l `detect_project_type()`.
- **Arbitrage f Domaine:** Ila kan l-modèle ML chakk (`domain_confidence < 0.72`), l-kalimat l-miftahiya dyal `detect_domain_from_prompt()` homa lli kayghalbou — haka *"ecole nomme ensi"* katmchi l *Université* machi l *Boulangerie*!
- **Jbid Smiyt L-Marque:** `extract_brand_name_from_prompt()` katjbed `ENSI`, `ENSIAS`, `Sourire Plus`, `Atlas Coffee` mn kalimat bhal *nomme / nommee / called / named*.

### 3 Amtila Kamlin mn L-Bdaya htal L-Akher

#### Mital 1: `"Créer un site web pour une ecole nomme ensi"`
1. **Analyste:** Tête 1 -> `WEB_SHOWCASE`; Domaine -> `"Système d'Information Universitaire"`; Marque -> `"ENSI"`; Entité -> `Ecole`; Titre -> `"École ENSI — Formations & Campus"`.
2. **Developpeur:** Kaysta3mel `get_domain_seed_items(..., domain=domain, brand_name="ENSI")` w kay3ammer 3 dyal l-formations haqiqiyin (*"Cycle Ingénieur & Sciences du Numérique — ENSI"*, *"Bachelor Développement Web, Data & Cloud — ENSI"*, *"Vie de Campus..."*) f blast *"Ecole Alpha"*.
3. **Testeur & Securite:** Kayrunni `pytest` (`4/4 PASS`) w OWASP (`100/100`).
4. **InterfaceUI:** Kaybayyen 🎓 f l-header, boutton *"Explorer les Formations"*, w formulaire d'admissions.

#### Mital 2: `"fais un convertisseur d'argent"`
1. **Analyste:** Tête 1 -> `INTERACTIVE_CALCULATOR` (`84.4%`), Tête 3a -> `has_unit_converter`, détecteur d l-3oumlat -> `Convertisseur de Devises & Change Multi-Monnaies`, w kaykteb PRD khass b `/api/v1/calculatrice/convertir`.
2. **Architecte:** Kayzid `POST /api/v1/calculatrice/convertir` m3a routes d calcul.
3. **Developpeur:** Kaygénéri API katda3em **7 devises** (`EUR, USD, MAD, GBP, CHF, CAD, JPY`) + unités physiques (`km, miles, kg, lb, °C, °F`), erreur `400` ila khallati devise m3a km, w hissab AST sécurisé bla `eval()` (`_eval_ast_node`).
4. **InterfaceUI:** Kaydir **Convertisseur de Devises howa l-lawel foq chacha** (`EUR -> USD` par défaut, raccourcis `100 EUR -> USD / MAD`, boutton `⇄` bach tqleb, w taux en direct), w kaykhalli l-calculatrice l-3adiya tahtou f `<details>` matwiya.

#### Mital 3: `"Application CRUD sécurisée de gestion des candidatures RH avec contrôle d'accès par token"`
1. Tête 1 -> `REST_API_CRUD`; Tête 2 -> `"Ressources Humaines & Recrutement"`; Tête 3a -> `has_sqlite_persistence`, `has_auth_security`; Tête 3b -> `high_security_owasp`.
2. **Developpeur:** Kaydir base `sqlite3` b requêtes paramétrées (`?`), middleware dyal sécurité (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`), w protection `X-API-Key` katqra `APP_API_KEY` mn l-environnement.
3. **Securite (`SQLInjectionVisitor`):** Kayt2akkad blli makayn la `f-string` la `%` la `.format()` la `+` f `execute()`, w kay3ti `100/100`.

---

## 6. Continuous Active Learning (`models/auto_learner.py`)

`AutoLearningEngine` kayjarrab rasou b tariqa automatique:
1. Kaygénéri prompt (`synthetic` wla via Gemini Flash `gemini`).
2. Kaydawzou f `MultiAgentOrchestrator` w kayhseb **Alignment Score**:
   $$\text{Score} = 0.50 \cdot \text{archetype\_match} + 0.25 \cdot (\text{pytest} == \text{PASS}) + 0.25 \cdot (\text{owasp} == 100) - 0.40 \cdot \text{hallucination}$$
3. **Imta kay3awed l-training?** **Ghir** ila ghlit l-ML f l-archetype wla domaine wla kan chakk (`confidence < 0.55`).
4. **Holdout Rollback Guard:** Qbel ma ysauvegardi `models/software_model.joblib`, kayimtahan l-modèle l-jdid 3la `holdout_prompts.json` (`271` jomla). Ila hbat l-accuracy wla F1 b 0.001%, **kayannuli kolchi w kayrja3 l l-qdim!**

---

## 7. Les Commandes & Plan dyal Soutenance Qoddam L-Prof

```powershell
python scripts/check_setup.py                # Vérifier l-environnement
python scripts/generate_offline_dataset.py   # Tawlid 1,541 cas
python scripts/train.py                      # CV groupée + Training 4-Heads + Holdout
python -m pytest -v                          # 93 tests kamlin najhin (93 passed)
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
python -m streamlit run ui/app.py --server.port 8501
```

### Demo f 3 Dqayeq Qoddam L-Prof
1. Kteb **`Créer un site web pour une ecole nomme ensi`** -> warrih `ENSI` t-jebdat, domaine *Université*, formations réelles, `4/4 PASS`, `100/100 OWASP`.
2. Kteb **`fais un convertisseur d'argent`** -> warrih `has_unit_converter`, l-interface l-lawla fiha `EUR -> USD`, boutton `⇄`, w 7 devises.
3. Kteb **`Application CRUD sécurisée de gestion des candidatures RH avec contrôle d'accès par token`** -> warrih `X-API-Key`, `sqlite3` b `?`, w `SQLInjectionVisitor`.
4. Warrih l-résultats f `train.py` (`3,140` cas uniques, `StratifiedGroupKFold(5)` **98.45%**, Holdout `271` cas **100.00%** Task / **98.15%** Domaine, w **`93 passed`** f `pytest`).

### As2ila Yqder Ysawelhom L-Prof + L-Ajwiba
1. **3lach khdamtou b Scikit-Learn local machi ChatGPT/Gemini API f kol prompt?**
   > Hit local kayjaweb f milliseconde, bla internet w bla coût, probabilités dyalou calibrées, w qadrin nqissouh b `StratifiedGroupKFold` (`98.45%`) w `holdout` (`100%`). Gemini kay3awen ghir f tawlid data (`auto_learner.py`).
2. **Kifach t2akkadtou makaynch Data Leakage f training?**
   > Hayyadna duplication b `sample_weight`, 3zalna `holdout_prompts.json` (`271` jomla) mn l-bdaya, w qassamna b `StratifiedGroupKFold(5)` 3la `core_group` bach l-paraphrases ma yt-farqouch bin train w validation.
3. **Wach les tests kat-exécutaw b ssa7 wla ghir syntax check?**
   > B ssa7! `AgentTesteur` kaykteb `main.py` w `test_main.py` f dossier temporaire m3zoul w kaylanci `python -m pytest` b `subprocess.run`.
4. **Kifach kat-hmiw l-code mn SQL Injection w `eval()`?**
   > Hisab mathématique kaydouz mn `_eval_ast_node` f blast `eval()`, SQLite kaysta3mel `?` paramétré, w `AgentSecurite` kaydouwez `SQLInjectionVisitor` 3la AST kamel.
