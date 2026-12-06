"""Résolution unifiée des chemins d'exécution (mode source Python ou binaire PyInstaller gelé)."""
from __future__ import annotations

import os
import sys
from pathlib import Path


def is_frozen() -> bool:
    """Retourne True lorsque l'application s'exécute depuis un exécutable PyInstaller."""
    return bool(getattr(sys, "frozen", False))


def get_bundle_root() -> Path:
    """Retourne la racine contenant les ressources empaquetées en lecture seule (modèles, static, data)."""
    if is_frozen() and hasattr(sys, "_MEIPASS"):
        return Path(getattr(sys, "_MEIPASS"))
    return Path(__file__).resolve().parents[1]


def get_workspace_root() -> Path:
    """Retourne la racine inscriptible où sauvegarder les projets générés (`output/`) et données locales."""
    custom = os.environ.get("MULTIAGENT_WORKSPACE_DIR", "").strip()
    if custom:
        return Path(custom).expanduser().resolve()
    if is_frozen():
        return Path.home() / "Documents" / "MultiAgentStudio"
    return Path(__file__).resolve().parents[1]
