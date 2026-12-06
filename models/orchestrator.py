"""Orchestrateur central du système multi-agents avec gestion de la rétroaction."""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, Optional

from models.state import ProjectState
from models.agents.analyste import AgentAnalyste
from models.agents.architecte import AgentArchitecte
from models.agents.developpeur import AgentDeveloppeur
from models.agents.testeur import AgentTesteur
from models.agents.securite import AgentSecurite
from models.agents.interface_ui import AgentInterfaceUI
from models.agents.devops import AgentDevOps

logger = logging.getLogger(__name__)


class MultiAgentOrchestrator:
    """Supervise la collaboration des 6 agents spécialisés et contrôle la boucle arrière."""

    def __init__(self, max_retries: int = 3):
        self.max_retries = max_retries

        # Instanciation des agents spécialisés
        self.analyste = AgentAnalyste()
        self.architecte = AgentArchitecte()
        self.developpeur = AgentDeveloppeur()
        self.testeur = AgentTesteur()
        self.securite = AgentSecurite()
        self.interface = AgentInterfaceUI()
        self.devops = AgentDevOps()

    def run(self, user_prompt: str, project_name: str = "projet-genere") -> ProjectState:
        """Exécute le pipeline complet du cadrage au paquet avec rétroaction automatique."""
        state: ProjectState = {
            "project_id": f"proj_{abs(hash(user_prompt)) % 100000}",
            "project_name": project_name,
            "user_prompt": user_prompt,
            "stage": "cadrage",
            "retry_count": 0,
            "max_retries": self.max_retries,
            "history": [],
            "errors": [],
            "cadrage": {},
            "modele": {},
            "api_code": {},
            "test_code": {},
            "test_results": {},
            "security_audit": {},
            "interface_code": {},
            "devops_config": {},
        }

        logger.info(f"Démarrage de l'orchestration pour le projet '{project_name}'")

        # Étape 1 : Cadrage (Agent Analyste)
        state = self.analyste.execute(state)

        # Étape 2 : Modèle (Agent Architecte)
        state = self.architecte.execute(state)

        # Étape 3 & 4 : Développeur + Testeur + Sécurité (avec rétroaction)
        loop_active = True
        while loop_active:
            state = self.developpeur.execute(state)
            state = self.testeur.execute(state)
            state = self.securite.execute(state)

            test_ok = state.get("test_results", {}).get("exit_code") == 0
            sec_ok = state.get("security_audit", {}).get("is_secure") is True

            if test_ok and sec_ok:
                loop_active = False
                logger.info("Tests et Sécurité validés avec succès.")
            else:
                retry_count = state.get("retry_count", 0) + 1
                state["retry_count"] = retry_count

                if retry_count <= self.max_retries:
                    logger.warning(
                        f"Rétroaction déclenchée (Itération {retry_count}/{self.max_retries}) : "
                        f"Renvoi du travail au Développeur pour correction."
                    )
                    # La boucle continue vers le développeur
                else:
                    logger.error("Plafond d'itérations de rétroaction atteint. Arrêt pour diagnostic.")
                    state["stage"] = "failed"
                    state["errors"].append("Nombre maximal de tentatives de rétroaction dépassé.")
                    return state

        # Étape 5 : Interface (Agent UI)
        state = self.interface.execute(state)

        # Étape 6 : Paquet (Agent DevOps)
        state = self.devops.execute(state)

        return state

    def save_artifacts_to_disk(self, state: ProjectState, base_dir: Path) -> Path:
        """Sauvegarde les fichiers générés dans le dossier output du projet."""
        target_dir = base_dir / "output" / state.get("project_name", "projet-genere")
        target_dir.mkdir(parents=True, exist_ok=True)

        # 1. Cadrage
        cadrage_dir = target_dir / "docs" / "cadrage"
        cadrage_dir.mkdir(parents=True, exist_ok=True)
        spec_text = (
            state.get("cadrage", {}).get("markdown_spec")
            or state.get("artifacts", {}).get("01_cadrage_spec.md", "")
        )
        (cadrage_dir / "SPEC.md").write_text(spec_text, encoding="utf-8")

        # 2. Code API
        api_dir = target_dir / "app"
        api_dir.mkdir(parents=True, exist_ok=True)
        for fname, content in state.get("api_code", {}).items():
            dest = api_dir / fname
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")

        # 3. Tests
        tests_dir = target_dir / "tests"
        tests_dir.mkdir(parents=True, exist_ok=True)
        for fname, content in state.get("test_code", {}).items():
            dest = tests_dir / fname
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")

        # 4. Interface UI
        ui_dir = target_dir / "ui"
        ui_dir.mkdir(parents=True, exist_ok=True)
        for fname, content in state.get("interface_code", {}).items():
            file_dest = ui_dir / fname
            file_dest.parent.mkdir(parents=True, exist_ok=True)
            file_dest.write_text(content, encoding="utf-8")

            # Si c'est un fichier public du site web, on le place aussi dans public/ à la racine du projet
            if fname.startswith("public/"):
                root_pub = target_dir / fname
                root_pub.parent.mkdir(parents=True, exist_ok=True)
                root_pub.write_text(content, encoding="utf-8")

        # 5. Paquet / DevOps
        for fname, content in state.get("devops_config", {}).items():
            (target_dir / fname).write_text(content, encoding="utf-8")

        return target_dir

