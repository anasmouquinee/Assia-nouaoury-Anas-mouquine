# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

ROOT = Path(SPECPATH).resolve().parent

hiddenimports = []
for pkg in (
    "app",
    "models",
    "scripts",
    "uvicorn",
    "fastapi",
    "starlette",
    "pydantic",
    "pydantic_core",
    "httpx",
    "httpcore",
    "anyio",
    "sniffio",
    "h11",
    "sklearn",
    "scipy",
    "joblib",
    "numpy",
    "pandas",
    "pytest",
    "_pytest",
    "pluggy",
    "packaging",
    "iniconfig",
    "dotenv",
):
    hiddenimports.extend(collect_submodules(pkg))

# Standard library imports commonly used inside dynamically generated FastAPI apps
hiddenimports.extend([
    "sqlite3",
    "ast",
    "operator",
    "math",
    "statistics",
    "hmac",
    "secrets",
    "uuid",
    "csv",
    "io",
    "json",
    "re",
    "time",
    "datetime",
    "urllib.request",
    "urllib.error",
    "multiprocessing",
    "email_validator",
])
hiddenimports = sorted(set(hiddenimports))

datas = [
    (str(ROOT / "app" / "static"), "app/static"),
    (str(ROOT / "models" / "software_model.joblib"), "models"),
    (str(ROOT / "data" / "sample_requests.json"), "data"),
    (str(ROOT / "data" / "active_learning_history.json"), "data"),
    (str(ROOT / "data" / "sample"), "data/sample"),
    (str(ROOT / "data" / "eval"), "data/eval"),
    (str(ROOT / "docs" / "cadrage"), "docs/cadrage"),
    (str(ROOT / "README.md"), "."),
    (str(ROOT / "CONSTRAINTS.md"), "."),
]
datas += collect_data_files("sklearn")
datas += collect_data_files("certifi")

a = Analysis(
    [str(ROOT / "app" / "launcher.py")],
    pathex=[str(ROOT)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter", "matplotlib", "IPython", "jupyter", "notebook"],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="MultiAgentStudio",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,
    disable_windowed_traceback=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="MultiAgentStudio",
)
