"""Tests de validation du packaging Python, du lanceur Desktop/CLI et des artefacts Windows."""
from __future__ import annotations

import tomllib
from pathlib import Path

from app.launcher import main as launcher_main
from models.runtime_paths import get_bundle_root, get_workspace_root


def test_pyproject_and_packaging_files_exist(root: Path):
    """Vérifie la présence et la validité de pyproject.toml, MANIFEST.in et des scripts Windows."""
    pyproject_file = root / "pyproject.toml"
    assert pyproject_file.is_file()
    data = tomllib.loads(pyproject_file.read_text(encoding="utf-8"))

    assert data["project"]["name"] == "multiagent-software"
    assert "multiagent-studio" in data["project"]["scripts"]
    assert "multiagent-train" in data["project"]["scripts"]

    assert (root / "MANIFEST.in").is_file()
    assert (root / "packaging" / "multiagent_studio.spec").is_file()
    assert (root / "packaging" / "installer.iss").is_file()
    assert (root / "packaging" / "build_all.ps1").is_file()


def test_launcher_check_and_cli_generation(tmp_path: Path):
    """Vérifie --check et la génération CLI complète avec sortie disque via app.launcher."""
    assert get_bundle_root().is_dir()
    assert get_workspace_root().is_dir()

    rc_check = launcher_main(["--check"])
    assert rc_check == 0

    rc_cli = launcher_main([
        "--prompt",
        "fais un convertisseur d'argent",
        "--save-dir",
        str(tmp_path),
    ])
    assert rc_cli == 0
    generated_dirs = list((tmp_path / "output").iterdir())
    assert len(generated_dirs) == 1
    proj_dir = generated_dirs[0]
    assert (proj_dir / "app" / "main.py").is_file()
    assert (proj_dir / "public" / "index.html").is_file()
    assert (proj_dir / "docs" / "cadrage" / "SPEC.md").is_file()
    assert (proj_dir / "Dockerfile").is_file()
