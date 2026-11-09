"""Tests de validation du modèle IA propre (Scikit-Learn).
Vérifie la présence du modèle sérialisé, la cohérence des prédictions et la non-régression.
"""
from pathlib import Path
import pytest
import joblib

MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "software_model.joblib"


@pytest.fixture(autouse=True)
def ensure_model_exists():
    """Garantit que le modèle est entraîné avant les tests si absent."""
    if not MODEL_PATH.exists():
        from scripts.train import train_and_save
        train_and_save()


def test_model_file_exists():
    """Le modèle sérialisé .joblib doit exister dans models/."""
    assert MODEL_PATH.exists(), f"Modèle introuvable à l'emplacement : {MODEL_PATH}"


def test_model_loading_and_prediction():
    """Le modèle doit pouvoir être chargé et produire une prédiction cohérente."""
    model = joblib.load(MODEL_PATH)
    res = model.predict("Créer une API de gestion des étudiants avec notes")
    assert "predicted_task_type" in res
    assert res["predicted_task_type"] == "REST_API_CRUD"
    assert res["confidence"] > 0.5
    assert res["predicted_architecture"] == "FastAPI_Pydantic_SQLite"


def test_model_web_showcase_prediction():
    """Le modèle doit correctement classifier une demande de site web vitrine."""
    model = joblib.load(MODEL_PATH)
    res = model.predict("Créer un site web vitrine avec hero section pour une agence")
    assert res["predicted_task_type"] == "WEB_SHOWCASE"
    assert res["predicted_architecture"] == "FastAPI_HTML5_VanillaCSS"
