"""Point d'entrée principal de l'API FastAPI et de l'interface Studio (TP3 & TP5)."""
from __future__ import annotations

from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from datetime import datetime, timezone

from app.routers.project_router import router as project_router
from models.runtime_paths import get_bundle_root

STATIC_DIR = get_bundle_root() / "app" / "static"
STATIC_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="Système Multi-Agents de Développement Logiciel",
    description="API et Studio Web orchestrant la collaboration des 6 agents spécialisés.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routeur API pour la génération de projets
app.include_router(project_router)


@app.get("/health", tags=["Diagnostic"])
def health_check():
    return {
        "status": "ok",
        "service": "multiagent-software-api",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "architecture": "Cadrage -> Modèle -> API -> Tests -> Interface -> Paquet",
    }


# Montage du Studio Web interactif (HTML5, Vanilla CSS, JS) à la racine
app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
