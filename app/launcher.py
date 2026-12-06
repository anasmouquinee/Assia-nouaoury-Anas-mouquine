"""Lanceur principal CLI et Desktop Windows pour Multi-Agent Software Studio."""
from __future__ import annotations

import argparse
import importlib
import multiprocessing
import os
import socket
import sys
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path
from typing import List, Optional

from models.runtime_paths import get_bundle_root, get_workspace_root, is_frozen


def _run_pytest_internal(pytest_args: List[str]) -> int:
    """Exécute pytest en sous-processus isolé depuis l'exécutable gelé PyInstaller."""
    cwd = Path.cwd()
    if str(cwd) not in sys.path:
        sys.path.insert(0, str(cwd))
    pythonpath_env = os.environ.get("PYTHONPATH", "")
    for entry in reversed([p for p in pythonpath_env.split(os.pathsep) if p]):
        if entry not in sys.path:
            sys.path.insert(0, entry)
    os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
    import pytest

    return int(pytest.main(pytest_args))


def _find_available_port(host: str, preferred_port: int) -> int:
    """Retourne preferred_port s'il est libre, sinon alloue un port TCP disponible."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        if sock.connect_ex((host, preferred_port)) != 0:
            return preferred_port
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind((host, 0))
        return int(sock.getsockname()[1])


def _open_browser_when_ready(url: str, timeout_s: float = 12.0) -> None:
    """Attend le endpoint /health puis ouvre automatiquement le navigateur."""
    health_url = f"{url.rstrip('/')}/health"
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(health_url, timeout=1.0) as resp:
                if resp.status == 200:
                    webbrowser.open(url)
                    return
        except Exception:
            time.sleep(0.25)


def _run_self_check() -> int:
    """Vérifie le modèle 4-têtes embarqué et les ressources Studio."""
    bundle_root = get_bundle_root()
    workspace_root = get_workspace_root()
    model_path = bundle_root / "models" / "software_model.joblib"
    static_index = bundle_root / "app" / "static" / "index.html"
    samples_file = bundle_root / "data" / "sample_requests.json"

    print("Multi-Agent Software Development Studio v1.0.0")
    print(f"  Frozen mode   : {is_frozen()}")
    print(f"  Bundle root   : {bundle_root}")
    print(f"  Workspace root: {workspace_root}")
    print(f"  ML model      : {'OK' if model_path.is_file() else 'MISSING'} ({model_path})")
    print(f"  Studio HTML   : {'OK' if static_index.is_file() else 'MISSING'} ({static_index})")
    print(f"  Sample cases  : {'OK' if samples_file.is_file() else 'MISSING'} ({samples_file})")

    for mod_name in ("fastapi", "uvicorn", "pydantic", "sklearn", "joblib", "pytest"):
        importlib.import_module(mod_name)
    from models.agents.analyste import AgentAnalyste

    analyste = AgentAnalyste()
    if analyste.model is None:
        print("ERROR: software_model.joblib failed to load.")
        return 1
    print("  Analyste model: LOADED")
    return 0


def _run_cli_generation(prompt: str, project_name: str, save_dir: Optional[str]) -> int:
    """Exécute la génération multi-agents en ligne de commande sans lancer le serveur web."""
    from models.orchestrator import MultiAgentOrchestrator

    orchestrator = MultiAgentOrchestrator(max_retries=3)
    state = orchestrator.run(user_prompt=prompt, project_name=project_name)
    if state.get("stage") == "failed":
        print(f"Generation failed: {state.get('errors', [])}", file=sys.stderr)
        return 1

    target_root = Path(save_dir).expanduser().resolve() if save_dir else get_workspace_root()
    out_dir = orchestrator.save_artifacts_to_disk(state, target_root)
    cadrage = state.get("cadrage", {})
    print(f"Project Title : {cadrage.get('titre_projet')}")
    print(f"Archetype     : {cadrage.get('type_projet')} ({cadrage.get('routing_source')})")
    print(f"Domain        : {cadrage.get('domain')}")
    print(f"Pytest Status : {state.get('test_results', {}).get('status')}")
    print(f"OWASP Score   : {state.get('security_audit', {}).get('owasp_score')}/100")
    print(f"Saved Output  : {out_dir}")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    """Point d'entrée unifié (Web Studio, CLI, diagnostic et sous-processus pytest)."""
    raw_args = list(sys.argv[1:] if argv is None else argv)
    if raw_args and raw_args[0] == "--run-pytest-internal":
        return _run_pytest_internal(raw_args[1:])

    parser = argparse.ArgumentParser(
        prog="multiagent-studio",
        description="Multi-Agent Software Development Studio — Launcher",
    )
    parser.add_argument("--host", default="127.0.0.1", help="Adresse d'écoute HTTP (défaut: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="Port HTTP souhaité (défaut: 8000)")
    parser.add_argument("--no-browser", action="store_true", help="Ne pas ouvrir le navigateur automatiquement")
    parser.add_argument("--check", action="store_true", help="Exécuter le diagnostic des ressources et quitter")
    parser.add_argument("--prompt", type=str, default=None, help="Générer directement un projet depuis un prompt CLI")
    parser.add_argument("--project-name", type=str, default="", help="Nom du projet en mode --prompt")
    parser.add_argument("--save-dir", type=str, default=None, help="Dossier de sortie personnalisé en mode --prompt")
    args = parser.parse_args(raw_args)

    if args.check:
        return _run_self_check()

    if args.prompt:
        return _run_cli_generation(args.prompt, args.project_name, args.save_dir)

    import uvicorn
    from app.main import app as fastapi_app

    chosen_port = _find_available_port(args.host, args.port)
    studio_url = f"http://{args.host}:{chosen_port}"
    workspace_dir = get_workspace_root()
    workspace_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 72)
    print("  Multi-Agent Software Development Studio v1.0.0")
    print("=" * 72)
    print(f"  Studio Web UI  : {studio_url}/")
    print(f"  Swagger API    : {studio_url}/docs")
    print(f"  Projects Output: {workspace_dir / 'output'}")
    print("  Press CTRL+C to stop the server.")
    print("=" * 72)

    if not args.no_browser:
        threading.Thread(target=_open_browser_when_ready, args=(studio_url,), daemon=True).start()

    uvicorn.run(fastapi_app, host=args.host, port=chosen_port, log_level="info")
    return 0


if __name__ == "__main__":
    multiprocessing.freeze_support()
    sys.exit(main())
