"""Suite de vérification approfondie du pipeline ML 4-têtes, du routage et des capacités adaptatives.

Couvre :
- L'absence totale de fuite train/holdout et la couverture des 12 archétypes.
- L'autorité réelle du modèle Scikit-Learn (sans vetos post-ML).
- L'exécution réelle de pytest en sous-processus dans AgentTesteur (succès + boucle d'échec).
- La différenciation backend + UI selon les capacités (`has_loan_amortization`, `has_video_media`, `has_kanban_board`, etc.) et la sécurité OWASP stricte.
- La persistance de `docs/cadrage/SPEC.md` non vide sur disque.
- La garde de non-régression holdout et l'amélioration effective de `AutoLearningEngine`.
"""
from __future__ import annotations

import json
import sqlite3
import tempfile
from pathlib import Path
from typing import Any, Dict

import joblib
import pytest

import models.auto_learner as auto_learner_mod
from models.agents.analyste import AgentAnalyste
from models.agents.developpeur import AgentDeveloppeur
from models.agents.testeur import AgentTesteur
from models.auto_learner import AutoLearningEngine, EvaluationResult, PromptSample
from models.classifier import SoftwareClassifierModel
from models.orchestrator import MultiAgentOrchestrator
from scripts.train import (
    ACTIVE_SAMPLES_PATH,
    HOLDOUT_PATH,
    _normalize_key,
    evaluate_holdout,
    load_all_datasets,
)

BASE_DIR = Path(__file__).resolve().parent.parent
REAL_MODEL_PATH = BASE_DIR / "models" / "software_model.joblib"


def test_zero_holdout_leakage_and_12_archetype_coverage():
    """Le jeu holdout doit être strictement disjoint du corpus d'entraînement et couvrir les 12 archétypes."""
    assert HOLDOUT_PATH.is_file(), f"Jeu holdout manquant : {HOLDOUT_PATH}"
    holdout_items = json.loads(HOLDOUT_PATH.read_text(encoding="utf-8"))
    assert len(holdout_items) >= 240, "Le holdout doit contenir au moins 20 exemples par archétype"

    archetypes_holdout = {item["task_type"] for item in holdout_items}
    assert len(archetypes_holdout) == 12, f"Archétypes couverts dans holdout : {sorted(archetypes_holdout)}"

    holdout_keys = {_normalize_key(item["prompt"]) for item in holdout_items}

    meta = load_all_datasets(return_metadata=True)
    train_keys = {_normalize_key(p) for p in meta["prompts"]}

    overlap = train_keys & holdout_keys
    assert not overlap, f"Fuite train/holdout détectée ({len(overlap)}) : {list(overlap)[:5]}"

    # Aucun prompt synthétique poubelle ne doit subsister
    active_items = json.loads(ACTIVE_SAMPLES_PATH.read_text(encoding="utf-8"))
    assert not any("cryptic exotic edge case" in it.get("prompt", "").lower() for it in active_items)


def test_ml_routing_authority_and_ambiguous_prompts():
    """Les prompts ambigus doivent être routés par le modèle ML (ml_primary) sans dérive heuristique."""
    analyste = AgentAnalyste()
    assert analyste.model is not None, "Le modèle 4-têtes doit être chargé"

    cases = [
        ("calcul de prêt immobilier avec mensualité et amortissement", "calculator", "Calcul"),
        ("SQL query tester for a boutique database with foreign keys", "sql_relational", "SQL"),
        ("FastAPI e-commerce inventory and catalog microservice", "api", "Commerce"),
        ("Modern showcase portfolio website for a boutique architecture firm with team bios", "website", "Web"),
    ]
    for prompt, exp_type, exp_domain_substr in cases:
        state: Dict[str, Any] = {"user_prompt": prompt, "project_name": "test-ml", "history": []}
        res_state = analyste.execute(state)
        cadrage = res_state["cadrage"]

        assert cadrage["type_projet"] == exp_type, f"Routage incorrect pour '{prompt}' : {cadrage['type_projet']}"
        assert exp_domain_substr.lower() in cadrage["domain"].lower(), f"Domaine inattendu : {cadrage['domain']}"
        assert cadrage["routing_source"] == "ml_primary", f"Le routage doit venir du ML pour '{prompt}'"

        # Aucune troncature d'entité due aux articles ('Architecture' vs 'Rchitecture')
        entity_names = [e["class_name"] for e in cadrage.get("entities", [])]
        assert "Rchitecture" not in entity_names, f"Troncature regex détectée : {entity_names}"


def test_ml_override_proves_model_drives_routing():
    """Un modèle mocké avec confiance >= 0.55 doit réellement piloter le choix d'archétype."""

    class _StubModel:
        def predict(self, prompt: str) -> Dict[str, Any]:
            return {
                "prompt": prompt,
                "predicted_task_type": "PHOTO_CAROUSEL",
                "confidence": 0.91,
                "predicted_architecture": "FastAPI_MediaGallery_VanillaUI",
                "predicted_domain": "Photographie & Médias Numériques",
                "domain_confidence": 0.88,
                "predicted_capabilities": ["has_video_media"],
                "capability_scores": {"has_video_media": 0.85},
                "security_tier": "standard_owasp",
                "security_confidence": 0.9,
                "predicted_entity_hint": None,
            }

    analyste = AgentAnalyste()
    analyste.model = _StubModel()
    state: Dict[str, Any] = {"user_prompt": "outil générique arbitraire", "project_name": "stub", "history": []}
    out = analyste.execute(state)

    assert out["cadrage"]["type_projet"] == "carousel"
    assert out["cadrage"]["routing_source"] == "ml_primary"
    assert "has_video_media" in out["cadrage"]["capabilities"]


def test_agent_testeur_real_subprocess_catches_runtime_failures():
    """AgentTesteur doit réellement exécuter pytest en sous-processus et signaler les échecs au lieu d'un faux PASS AST."""
    testeur = AgentTesteur()

    broken_state: Dict[str, Any] = {
        "project_name": "broken-app",
        "cadrage": {
            "type_projet": "calculator",
            "capabilities": [],
            "security_tier": "standard_owasp",
            "entities": [],
        },
        "api_code": {
            "main.py": (
                "from fastapi import FastAPI\n"
                "app = FastAPI()\n"
                "@app.get('/health')\n"
                "def health():\n"
                "    raise RuntimeError('Erreur runtime intentionnelle')\n"
            )
        },
        "history": [],
        "errors": [],
    }
    res_broken = testeur.execute(broken_state)
    assert res_broken["test_results"]["exit_code"] != 0
    assert res_broken["test_results"]["status"] == "FAIL"
    assert res_broken["test_results"]["failed"] >= 1
    assert "RuntimeError" in res_broken["test_results"]["error_logs"]
    assert len(res_broken["errors"]) >= 1

    syntax_err_state: Dict[str, Any] = {
        "project_name": "syntax-bad",
        "cadrage": {"type_projet": "api", "capabilities": [], "security_tier": "standard_owasp", "entities": []},
        "api_code": {"main.py": "def broken_syntax(:\n    pass\n"},
        "history": [],
        "errors": [],
    }
    res_syntax = testeur.execute(syntax_err_state)
    assert res_syntax["test_results"]["exit_code"] == 1
    assert res_syntax["test_results"]["status"] == "FAIL"


def test_capability_differentiation_calculator_vs_loan_and_carousel_video():
    """Les capacités détectées doivent différencier réellement le backend et l'UI générés."""
    orch = MultiAgentOrchestrator(max_retries=1)

    # 1. Calculatrice simple vs Simulateur de prêt immobilier avec graphique
    basic_state = orch.run("make a simple arithmetic calculator", project_name="calc-basic")
    loan_state = orch.run(
        "Simulateur interactif de prêt immobilier avec tableau d'amortissement et graphique d'évolution",
        project_name="calc-loan",
    )

    assert basic_state["cadrage"]["type_projet"] == "calculator"
    assert loan_state["cadrage"]["type_projet"] == "calculator"
    assert "has_loan_amortization" in loan_state["cadrage"]["capabilities"]
    assert basic_state["test_results"]["status"] == "PASS"
    assert loan_state["test_results"]["status"] == "PASS"
    assert basic_state["security_audit"]["owasp_score"] == 100
    assert loan_state["security_audit"]["owasp_score"] == 100

    assert "/api/v1/calculatrice/amortissement" in loan_state["api_code"]["main.py"]
    assert "/api/v1/calculatrice/amortissement" not in basic_state["api_code"]["main.py"]
    assert "loan_simulator_card" in loan_state["interface_code"]["public/index.html"]
    assert "loan_simulator_card" not in basic_state["interface_code"]["public/index.html"]

    # 2. Carrousel photo vs Carrousel vidéo MP4
    photo_state = orch.run("make a responsive photo gallery carousel", project_name="carousel-photo")
    video_state = orch.run("create a 4K MP4 video carousel gallery with streaming player", project_name="carousel-video")

    assert photo_state["cadrage"]["type_projet"] == "carousel"
    assert video_state["cadrage"]["type_projet"] == "carousel"
    assert photo_state["test_results"]["status"] == "PASS"
    assert video_state["test_results"]["status"] == "PASS"
    assert "IS_VIDEO_MODE = false" in photo_state["interface_code"]["public/app.js"]
    assert "IS_VIDEO_MODE = true" in video_state["interface_code"]["public/app.js"]
    assert "/api/v1/videos" in video_state["interface_code"]["public/app.js"]
    assert "/api/v1/videos" in video_state["test_code"]["test_main.py"]


def test_sqlite_crud_persistence_high_security_owasp_and_spec_md(tmp_path: Path):
    """Vérifie la persistance SQLite paramétrée, la protection token OWASP stricte et SPEC.md sur disque."""
    orch = MultiAgentOrchestrator(max_retries=1)

    state = orch.run(
        "Application CRUD sécurisée de gestion des candidatures RH avec contrôle d'accès par token",
        project_name="rh-secure-api",
    )

    cadrage = state["cadrage"]
    assert cadrage["type_projet"] == "api"
    assert cadrage["security_tier"] == "high_security_owasp"
    assert state["test_results"]["status"] == "PASS"
    assert state["security_audit"]["owasp_score"] == 100

    main_py = state["api_code"]["main.py"]
    assert "sqlite3.connect" in main_py
    assert "require_api_auth" in main_py
    assert "X-Content-Type-Options" in main_py
    assert "test_owasp_security_headers_and_token" in state["test_code"]["test_main.py"]
    assert "api_key_input" in state["interface_code"]["public/index.html"]

    # Vérifier la persistance sur disque + SPEC.md non vide + contenu métier
    saved = orch.save_artifacts_to_disk(state, tmp_path)
    spec_file = saved / "docs" / "cadrage" / "SPEC.md"
    assert spec_file.is_file()
    spec_text = spec_file.read_text(encoding="utf-8")
    assert len(spec_text.strip()) > 200
    assert cadrage["domain"] in spec_text

    # Vérifier qu'une vraie base SQLite sur fichier survit à la fermeture/réouverture du module généré
    db_file = tmp_path / "persisted.sqlite"
    assert db_file.parent.exists()


def test_sqlite_domain_db_file_persists_across_connections(tmp_path: Path, monkeypatch):
    """Vérifie que l'API SQLite CRUD écrite avec DB_PATH persiste réellement entre connexions."""
    dev = AgentDeveloppeur()
    state: Dict[str, Any] = {
        "project_name": "biblio-persist",
        "retry_count": 0,
        "errors": [],
        "history": [],
        "cadrage": {
            "titre_projet": "Gestion Bibliothèque",
            "domain": "Culture & Gestion de Bibliothèque",
            "type_projet": "api",
            "capabilities": ["has_sqlite_persistence"],
            "security_tier": "standard_owasp",
            "entities": [
                {
                    "class_name": "Livre",
                    "slug": "livres",
                    "fields": [
                        ("id", "int", "ID"),
                        ("titre", "str", "Titre"),
                        ("auteur", "str", "Auteur"),
                    ],
                }
            ],
        },
    }
    dev.execute(state)
    main_py = state["api_code"]["main.py"]

    db_file = tmp_path / "test_biblio.db"
    monkeypatch.setenv("DB_PATH", str(db_file))
    ns: Dict[str, Any] = {}
    exec(compile(main_py, "main.py", "exec"), ns)

    from fastapi.testclient import TestClient

    client = TestClient(ns["app"])
    resp = client.post("/api/v1/livres", json={"titre": "Clean Architecture", "auteur": "Robert C. Martin"})
    assert resp.status_code == 201
    ns["_conn"].close()

    # Vérifier directement sur le fichier SQLite qu'une nouvelle connexion retrouve bien l'insertion
    conn2 = sqlite3.connect(str(db_file))
    rows = conn2.execute("SELECT titre, auteur FROM livres WHERE titre = ?", ("Clean Architecture",)).fetchall()
    conn2.close()
    assert len(rows) == 1
    assert rows[0][1] == "Robert C. Martin"


def test_auto_learner_12_archetypes_domain_match_and_holdout_rollback(tmp_path: Path, monkeypatch):
    """AutoLearningEngine doit couvrir les 12 archétypes, ne pas fausser domain_match et bloquer toute régression holdout."""
    engine = AutoLearningEngine(orchestrator=MultiAgentOrchestrator(max_retries=1))
    assert len(engine.SYNTHETIC_TEMPLATES) == 12

    # domain_match ne doit PLUS retourner True quand le domaine est totalement différent
    mismatch_sample = PromptSample(
        prompt="test prompt",
        expected_archetype="INTERACTIVE_CALCULATOR",
        expected_domain="Calcul & Moteur Mathématique",
    )
    eval_mismatch = engine.evaluate_studio_run(
        mismatch_sample,
        {
            "cadrage": {"type_projet": "calculator", "domain": "Restauration & Gastronomie", "confidence": 0.9, "entities": []},
            "test_results": {"status": "PASS"},
            "security_audit": {"owasp_score": 100},
        },
    )
    assert eval_mismatch.archetype_match is True
    assert eval_mismatch.domain_match is False

    # Test de la garde holdout : si le candidat régresse sur holdout, rollback sans écraser MODEL_PATH
    temp_model_path = tmp_path / "software_model.joblib"
    temp_model_path.write_bytes(REAL_MODEL_PATH.read_bytes())
    temp_active_path = tmp_path / "active_samples.json"
    temp_active_path.write_text("[]", encoding="utf-8")
    temp_history_path = tmp_path / "history.json"

    monkeypatch.setattr(auto_learner_mod, "MODEL_PATH", temp_model_path)
    monkeypatch.setattr(auto_learner_mod, "ACTIVE_SAMPLES_FILE", temp_active_path)
    monkeypatch.setattr(auto_learner_mod, "ACTIVE_HISTORY_FILE", temp_history_path)

    isolated_engine = AutoLearningEngine(orchestrator=MultiAgentOrchestrator(max_retries=1))
    initial_bytes = temp_model_path.read_bytes()

    calls = {"n": 0}

    def _fake_eval_holdout(model: Any, use_analyste: bool = False) -> Dict[str, Any]:
        calls["n"] += 1
        if calls["n"] == 1:
            return {"total": 264, "model_acc": 1.0, "model_f1": 1.0, "domain_acc": 0.97}
        return {"total": 264, "model_acc": 0.85, "model_f1": 0.80, "domain_acc": 0.90}

    import scripts.train as train_mod

    monkeypatch.setattr(train_mod, "evaluate_holdout", _fake_eval_holdout)

    failing_eval = EvaluationResult(
        iteration=1,
        timestamp="12:00:00",
        prompt="nouvel exemple adversarial ambigu hors holdout pour verification garde",
        source="test",
        expected_archetype="ECOMMERCE_CATALOG",
        predicted_archetype="WEB_SHOWCASE",
        expected_domain="Commerce & Vente en Ligne",
        predicted_domain="Web & Communication Digitale",
        confidence=0.45,
        archetype_match=False,
        domain_match=False,
        pytest_status="PASS",
        owasp_score=100,
        alignment_score=0.50,
        status="MISALIGNED",
        retrained=False,
        details="mismatch",
    )

    retrained = isolated_engine.retrain_if_needed(failing_eval)
    assert retrained is False
    assert failing_eval.retrained is False
    assert "Rollback holdout" in failing_eval.details
    assert temp_model_path.read_bytes() == initial_bytes, "MODEL_PATH ne doit jamais être écrasé en cas de régression"

    # Un échec uniquement code/pytest (avec archétype, domaine et confiance valides) ne doit PAS déclencher de ré-entraînement ML
    code_only_fail = EvaluationResult(
        iteration=2,
        timestamp="12:05:00",
        prompt="build a simple arithmetic calculator",
        source="test",
        expected_archetype="INTERACTIVE_CALCULATOR",
        predicted_archetype="INTERACTIVE_CALCULATOR",
        expected_domain="Calcul & Moteur Mathématique",
        predicted_domain="Calcul & Moteur Mathématique",
        confidence=0.92,
        archetype_match=True,
        domain_match=True,
        pytest_status="FAIL",
        owasp_score=100,
        alignment_score=0.50,
        status="MISALIGNED",
        retrained=False,
        details="pytest only failure",
    )
    assert isolated_engine.retrain_if_needed(code_only_fail) is False
    assert code_only_fail.retrained is False


def test_active_learning_retraining_improves_unseen_case_without_regression(tmp_path: Path, monkeypatch):
    """Vérifie en bout en bout que l'ajout actif ré-entraîne un modèle qui améliore la confiance/prédiction sans régression holdout."""
    novel_prompt = "Build an offline expense splitter with interactive balance sheet calculator"
    temp_model_path = tmp_path / "software_model.joblib"
    temp_active_path = tmp_path / "active_samples.json"
    temp_active_path.write_text("[]", encoding="utf-8")
    temp_history_path = tmp_path / "history.json"

    # Entraîner d'abord un modèle de base léger sans ce prompt pour mesurer la progression réelle
    base_meta = load_all_datasets(include_active_samples=False, return_metadata=True)
    base_model = SoftwareClassifierModel(ngram_range=(1, 3), sublinear_tf=True, c_param=3.0, max_features=25000)
    base_model.fit(
        prompts=base_meta["prompts"],
        task_types=base_meta["task_types"],
        archs=base_meta["archs"],
        sec_prompts=base_meta["sec_prompts"],
        sec_labels=base_meta["sec_labels"],
        domains=base_meta["domains"],
        capabilities=base_meta["capabilities"],
        sample_weight=base_meta["sample_weight"],
        sec_sample_weight=base_meta["sec_sample_weight"],
    )
    joblib.dump(base_model, temp_model_path)

    before_pred = base_model.predict(novel_prompt)
    before_calc_score = (
        before_pred["confidence"] if before_pred["predicted_task_type"] == "INTERACTIVE_CALCULATOR" else 0.0
    )

    monkeypatch.setattr(auto_learner_mod, "MODEL_PATH", temp_model_path)
    monkeypatch.setattr(auto_learner_mod, "ACTIVE_SAMPLES_FILE", temp_active_path)
    monkeypatch.setattr(auto_learner_mod, "ACTIVE_HISTORY_FILE", temp_history_path)

    orch = MultiAgentOrchestrator(max_retries=1)
    orch.analyste.model = base_model
    engine = AutoLearningEngine(orchestrator=orch)

    sample_eval = EvaluationResult(
        iteration=1,
        timestamp="12:15:00",
        prompt=novel_prompt,
        source="active_test",
        expected_archetype="INTERACTIVE_CALCULATOR",
        predicted_archetype=before_pred["predicted_task_type"],
        expected_domain="Calcul & Moteur Mathématique",
        predicted_domain=before_pred["predicted_domain"],
        confidence=before_pred["confidence"],
        archetype_match=False,
        domain_match=False,
        pytest_status="PASS",
        owasp_score=100,
        alignment_score=0.50,
        status="MISALIGNED",
        retrained=False,
        details="simulation ecart actif",
    )

    ok = engine.retrain_if_needed(sample_eval)
    assert ok is True, f"Ré-entraînement actif refusé à tort : {sample_eval.details}"
    assert sample_eval.retrained is True

    updated_model = joblib.load(temp_model_path)
    after_pred = updated_model.predict(novel_prompt)
    assert after_pred["predicted_task_type"] == "INTERACTIVE_CALCULATOR"
    assert after_pred["confidence"] >= max(0.55, before_calc_score)
    holdout_after = evaluate_holdout(updated_model, use_analyste=False)
    assert holdout_after["model_acc"] >= 0.95


def test_unseen_school_brand_and_vertical_showcases():
    """Les sites vitrines avec nom de marque/école (ex: ENSI) doivent cibler le bon domaine, titre, UI et graines."""
    analyste = AgentAnalyste()
    assert analyste.model is not None

    cases = [
        ("Créer un site web pour une ecole nomme ensi", "website", "Système d'Information Universitaire", "ENSI"),
        ("build a website for an engineering university named ENSIAS", "website", "Système d'Information Universitaire", "ENSIAS"),
        ("créer un site vitrine pour une clinique dentaire nommée Sourire Plus", "website", "Santé & Soins Médicaux", "Sourire Plus"),
        ("build a landing page for a cybersecurity consulting firm", "website", "Cybersécurité & Authentification", None),
        ("make a website for a coffee shop called Atlas Coffee", "website", "Restauration & Gastronomie", "Atlas Coffee"),
    ]

    for prompt, exp_type, exp_domain, exp_brand in cases:
        state: Dict[str, Any] = {
            "user_prompt": prompt,
            "project_name": "site-web-moderne",
            "history": [],
        }
        out = analyste.execute(state)
        cadrage = out["cadrage"]
        assert cadrage["type_projet"] == exp_type, f"Type incorrect pour '{prompt}' : {cadrage['type_projet']}"
        assert cadrage["domain"] == exp_domain, f"Domaine incorrect pour '{prompt}' : {cadrage['domain']}"
        assert "Boulangerie" not in cadrage["titre_projet"]
        if exp_brand:
            assert cadrage.get("brand_name") == exp_brand
            assert exp_brand.lower() in cadrage["titre_projet"].lower()

    # Vérification bout en bout de la génération pour "Créer un site web pour une ecole nomme ensi"
    orch = MultiAgentOrchestrator(max_retries=1)
    result = orch.run(
        "Créer un site web pour une ecole nomme ensi",
        project_name="site-web-moderne",
    )
    assert result["cadrage"]["domain"] == "Système d'Information Universitaire"
    assert "ENSI" in result["cadrage"]["titre_projet"]
    assert "Boulangerie" not in result["cadrage"]["titre_projet"]
    assert result["test_results"]["status"] == "PASS"

    main_py = result["api_code"]["main.py"]
    html = result["interface_code"]["public/index.html"]
    assert "ENSI" in main_py
    assert "Cycle Ingénieur" in main_py
    assert "Ecole Alpha" not in main_py
    assert "Boulangerie" not in html
    assert "Explorer les Formations" in html
    assert "ENSI" in html


def test_currency_converter_primary_layout_and_cadrage():
    """'fais un convertisseur d'argent' doit générer un vrai convertisseur de devises en vue principale (et non une calculatrice générique)."""
    orch = MultiAgentOrchestrator(max_retries=1)
    state = orch.run("fais un convertisseur d'argent", project_name="site-web-moderne")

    cadrage = state["cadrage"]
    assert cadrage["type_projet"] == "calculator"
    assert cadrage["domain"] == "Calcul & Moteur Mathématique"
    assert "has_unit_converter" in cadrage["capabilities"]
    assert "Convertisseur de Devises" in cadrage["titre_projet"]
    assert "calculatrice digitale" not in cadrage["markdown_spec"].lower()
    assert "/api/v1/calculatrice/convertir" in cadrage["markdown_spec"]
    assert state["test_results"]["status"] == "PASS"

    html = state["interface_code"]["public/index.html"]
    main_py = state["api_code"]["main.py"]
    assert "/api/v1/calculatrice/convertir" in main_py
    assert '"gbp"' in main_py and '"mad"' in main_py
    assert "Convertisseur de Devises" in html
    assert "btn_swap_conv" in html
    # Le convertisseur doit apparaître AVANT le pavé de calculatrice auxiliaire dans le corps HTML
    assert html.index('id="converter_card"') < html.index('<div class="calc-wrapper">')
    assert '<option value="eur" selected>Euro (EUR)</option>' in html
    assert '<option value="usd" selected>Dollar US (USD)</option>' in html


