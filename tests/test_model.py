"""Tests de validation du modèle IA propre (Scikit-Learn).
Vérifie la présence du modèle sérialisé, la cohérence des prédictions et l'extraction d'entités NLP.
"""
from pathlib import Path
import pytest
import joblib

from models.nlp_engine import extract_entities_from_prompt, detect_domain_from_prompt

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


def test_nlp_entity_extraction_arbitrary_domains():
    """Vérifie l'extraction dynamique d'entités pour différents métiers."""
    # Cas bibliothèque
    biblio_entities = extract_entities_from_prompt("Gestion de bibliothèque avec livres, emprunts et adhérents")
    class_names = [e["class_name"] for e in biblio_entities]
    assert "Livre" in class_names
    assert "Emprunt" in class_names
    assert "Adherent" in class_names

    # Cas clinique vétérinaire
    veto_entities = extract_entities_from_prompt("Clinique vétérinaire pour animaux, consultations et vaccins")
    veto_names = [e["class_name"] for e in veto_entities]
    assert "Animal" in veto_names
    assert "Consultation" in veto_names
    assert "Vaccin" in veto_names


def test_nlp_domain_detection():
    """Vérifie la détection du domaine métier à partir du prompt."""
    assert "Bibliothèque" in detect_domain_from_prompt("Gestion des livres d'une bibliothèque")
    assert "Santé" in detect_domain_from_prompt("Clinique vétérinaire pour animaux et consultations")
    assert "Hôtellerie" in detect_domain_from_prompt("Réservation de chambres d'hôtel")
