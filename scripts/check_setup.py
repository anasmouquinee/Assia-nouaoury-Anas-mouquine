#!/usr/bin/env python
"""Diagnostic lisible de l'environnement : versions, dossiers, fichiers, Git."""
from __future__ import annotations

import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_DIRS = ["data", "models", "app", "ui", "tests", "scripts", "docs/cadrage"]
REQUIRED_FILES = ["README.md", "requirements.txt", ".gitignore", ".env.example"]
CORE_PACKAGES = {"pytest": "pytest", "pydantic": "pydantic", "fastapi": "fastapi", "streamlit": "streamlit"}
GITIGNORE_MUST_CONTAIN = [".venv/", "__pycache__/", ".env", "models/", "mlruns/"]

errors = 0
warnings = 0

def ok(msg: str) -> None:
    print(f"  OK         {msg}")

def warn(msg: str) -> None:
    global warnings
    warnings += 1
    print(f"  ATTENTION  {msg}")

def err(msg: str) -> None:
    global errors
    errors += 1
    print(f"  ERREUR     {msg}")

def check_python() -> None:
    print("\n--- 1. Python ---")
    v = sys.version_info
    if (v.major, v.minor) == (3, 11):
        ok(f"version {v.major}.{v.minor}.{v.micro}")
    elif v.major == 3 and v.minor >= 10:
        warn(f"version {v.major}.{v.minor} (3.11 recommandé)")
    else:
        err(f"version {v.major}.{v.minor} : installer Python 3.11")

def check_packages() -> None:
    print("\n--- 2. Paquets ---")
    for mod, pkg in CORE_PACKAGES.items():
        try:
            importlib.import_module(mod)
            ok(f"{pkg} disponible")
        except ImportError:
            warn(f"{pkg} manquant (pip install -r requirements.txt)")

def check_directories() -> None:
    print("\n--- 3. Dossiers requis ---")
    for d in REQUIRED_DIRS:
        p = ROOT / d
        if p.is_dir():
            ok(f"{d}/")
        else:
            err(f"dossier manquant : {d}/")

def check_files() -> None:
    print("\n--- 4. Fichiers requis ---")
    for f in REQUIRED_FILES:
        p = ROOT / f
        if p.is_file():
            ok(f)
        else:
            err(f"fichier manquant : {f}")

def check_gitignore() -> None:
    print("\n--- 5. Configuration .gitignore ---")
    p = ROOT / ".gitignore"
    if not p.is_file():
        err(".gitignore absent")
        return
    content = p.read_text(encoding="utf-8")
    for pat in GITIGNORE_MUST_CONTAIN:
        if pat in content:
            ok(f"contient {pat}")
        else:
            err(f"manque {pat}")

def main() -> int:
    print("=" * 50)
    print(" Diagnostic : Multi-Agent Software Engineering Factory")
    print("=" * 50)
    check_python()
    check_packages()
    check_directories()
    check_files()
    check_gitignore()
    print("\n" + "=" * 50)
    if errors == 0:
        print(f"Bilan : Environnement valide ({warnings} avertissement(s))")
        return 0
    else:
        print(f"Bilan : {errors} erreur(s) bloquante(s), {warnings} avertissement(s)")
        return 1

if __name__ == "__main__":
    sys.exit(main())

