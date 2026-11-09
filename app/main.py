"""Point d'entrée principal de l'API FastAPI (TP3)."""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timezone

from app.routers.project_router import router as project_router

app = FastAPI(
    title="Système Multi-Agents de Développement Logiciel",
    description="API orchestrant la collaboration d'agents spécialisés (Analyste, Architecte, Développeur, Testeur, Sécurité, DevOps).",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(project_router)


@app.get("/health", tags=["Diagnostic"])
def health_check():
    return {
        "status": "ok",
        "service": "multiagent-software-api",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "architecture": "Cadrage -> Modèle -> API -> Tests -> Interface -> Paquet",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)

