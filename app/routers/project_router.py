"""Routeur pour la gestion et la génération de projets multi-agents."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from models.orchestrator import MultiAgentOrchestrator
from models.runtime_paths import get_bundle_root, get_workspace_root
from models.state import ProjectState

router = APIRouter(prefix="/api/projects", tags=["Projets Multi-Agents"])
ROOT = get_bundle_root()
WORKSPACE_ROOT = get_workspace_root()


class GenerationRequest(BaseModel):
    user_prompt: str = Field(..., min_length=3, description="Demande en langage naturel décrivant le logiciel")
    project_name: str = Field("", description="Identifiant ou titre du projet (vide pour auto-déduction)")
    save_to_disk: bool = Field(True, description="Enregistrer les fichiers générés dans le dossier output/")


class GenerationResponse(BaseModel):
    project_id: str
    project_name: str
    stage: str
    retry_count: int
    history_events: int
    test_status: str
    security_status: str
    output_path: str = ""
    summary: Dict[str, Any]
    artifacts: Dict[str, Any] = Field(default_factory=dict)


@router.get("/samples", summary="Récupérer les cas d'exemples de logiciels")
def get_sample_requests() -> List[Dict[str, Any]]:
    samples_file = ROOT / "data" / "sample_requests.json"
    if not samples_file.is_file():
        return []
    return json.loads(samples_file.read_text(encoding="utf-8"))


@router.post("/generate", response_model=GenerationResponse, status_code=status.HTTP_200_OK)
def generate_project(req: GenerationRequest):
    orchestrator = MultiAgentOrchestrator(max_retries=3)
    final_state = orchestrator.run(user_prompt=req.user_prompt, project_name=req.project_name)

    if final_state.get("stage") == "failed":
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Échec de l'orchestration : {', '.join(final_state.get('errors', []))}"
        )

    output_path_str = ""
    if req.save_to_disk:
        out_dir = orchestrator.save_artifacts_to_disk(final_state, WORKSPACE_ROOT)
        output_path_str = str(out_dir)

    return GenerationResponse(
        project_id=final_state.get("project_id", "unknown"),
        project_name=final_state.get("project_name", req.project_name),
        stage=final_state.get("stage", "complete"),
        retry_count=final_state.get("retry_count", 0),
        history_events=len(final_state.get("history", [])),
        test_status=final_state.get("test_results", {}).get("status", "UNKNOWN"),
        security_status=final_state.get("security_audit", {}).get("status", "UNKNOWN"),
        output_path=output_path_str,
        summary={
            "cadrage_titre": final_state.get("cadrage", {}).get("titre_projet"),
            "endpoints_planifies": len(final_state.get("modele", {}).get("endpoints_planifies", [])),
            "fichiers_api": list(final_state.get("api_code", {}).keys()),
            "fichiers_tests": list(final_state.get("test_code", {}).keys()),
            "fichiers_ui": list(final_state.get("interface_code", {}).keys()),
            "fichiers_devops": list(final_state.get("devops_config", {}).keys()),
        },
        artifacts={
            "cadrage": final_state.get("cadrage", {}),
            "modele": final_state.get("modele", {}),
            "api_code": final_state.get("api_code", {}),
            "test_code": final_state.get("test_code", {}),
            "test_results": final_state.get("test_results", {}),
            "security_audit": final_state.get("security_audit", {}),
            "interface_code": final_state.get("interface_code", {}),
            "devops_config": final_state.get("devops_config", {}),
            "history": final_state.get("history", []),
        }
    )
