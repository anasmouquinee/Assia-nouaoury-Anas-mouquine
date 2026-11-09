"""Tests unitaires et d'intégration de l'orchestrateur multi-agents."""
from pathlib import Path
import pytest

from models.orchestrator import MultiAgentOrchestrator
from models.state import ProjectState


def test_orchestrator_initialization():
    orch = MultiAgentOrchestrator(max_retries=3)
    assert orch.max_retries == 3
    assert orch.analyste.name == "Agent Analyste"
    assert orch.devops.name == "Agent DevOps"


def test_full_pipeline_execution():
    orch = MultiAgentOrchestrator(max_retries=3)
    prompt = "Créer une API de gestion de stock avec alertes"
    state = orch.run(user_prompt=prompt, project_name="test-stock-api")

    # Vérification des étapes obligatoires
    assert state["stage"] == "complete"
    assert "cadrage" in state and state["cadrage"]["titre_projet"] == "test-stock-api"
    assert "modele" in state and "endpoints_planifies" in state["modele"]
    assert "api_code" in state and "main.py" in state["api_code"]
    assert "test_results" in state and state["test_results"]["exit_code"] == 0
    assert "security_audit" in state and state["security_audit"]["is_secure"] is True
    assert "interface_code" in state and "ui_app.py" in state["interface_code"]
    assert "devops_config" in state and "Dockerfile" in state["devops_config"]
    assert len(state["history"]) >= 6


def test_artifacts_saving_to_disk(tmp_path: Path):
    orch = MultiAgentOrchestrator(max_retries=3)
    state = orch.run(user_prompt="API de test", project_name="artefact-test")
    saved_dir = orch.save_artifacts_to_disk(state, tmp_path)

    assert (saved_dir / "docs" / "cadrage" / "SPEC.md").is_file()
    assert (saved_dir / "app" / "main.py").is_file()
    assert (saved_dir / "tests" / "test_main.py").is_file()
    assert (saved_dir / "ui" / "ui_app.py").is_file()
    assert (saved_dir / "Dockerfile").is_file()
    assert (saved_dir / "docker-compose.yml").is_file()

