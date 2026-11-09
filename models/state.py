"""Définition de l'état partagé (Shared State / Blackboard) pour le système multi-agents."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, TypedDict


class ProjectState(TypedDict, total=False):
    """Contrat de données partagé entre tous les agents du cycle de vie logiciel."""
    project_id: str
    project_name: str
    user_prompt: str
    stage: str  # cadrage | modele | api | tests | securite | interface | paquet | complete | failed

    # Artefacts produits par chaque étape
    cadrage: Dict[str, Any]
    modele: Dict[str, Any]
    api_code: Dict[str, str]       # chemin relatif -> contenu code source
    test_code: Dict[str, str]      # chemin relatif -> code tests pytest
    test_results: Dict[str, Any]   # exit_code, passed, failed, error_logs
    security_audit: Dict[str, Any] # score, vulnerabilities, status
    interface_code: Dict[str, str] # fichiers UI (Streamlit/HTML)
    devops_config: Dict[str, str]  # Dockerfile, compose, CI

    # Métadonnées d'orchestration et rétroaction
    retry_count: int               # Compteur pour la boucle arrière (max 3)
    max_retries: int               # Plafond anti-boucle infinie
    history: List[Dict[str, Any]]  # Journal d'audit chronologique
    errors: List[str]              # Diagnostics actifs

