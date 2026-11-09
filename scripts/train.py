"""Script d'entraînement et de sérialisation du modèle IA propre (Scikit-Learn NLP).
Entraîne un classifieur de tâches logicielles et recommandeur d'architectures à partir de requêtes textuelles.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

# Ajouter la racine du projet au sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import joblib
from sklearn.metrics import classification_report, accuracy_score

from models.classifier import SoftwareClassifierModel

DATA_PATH = BASE_DIR / "data" / "sample" / "software_prompts.json"
MODEL_PATH = BASE_DIR / "models" / "software_model.joblib"


TRAINING_DATASET = [
    # Requêtes REST API CRUD
    {"prompt": "Créer une API REST de gestion des étudiants avec notes et filières", "domain": "Universitaire", "task_type": "REST_API_CRUD", "arch": "FastAPI_Pydantic_SQLite"},
    {"prompt": "Développer une API pour gérer les cours, inscriptions et examens d'une école", "domain": "Universitaire", "task_type": "REST_API_CRUD", "arch": "FastAPI_Pydantic_SQLite"},
    {"prompt": "API de gestion d'inventaire e-commerce avec stock, produits et catégories", "domain": "E-Commerce", "task_type": "REST_API_CRUD", "arch": "FastAPI_Pydantic_SQLite"},
    {"prompt": "Créer un backend pour catalogue de produits, paniers d'achat et commandes", "domain": "E-Commerce", "task_type": "REST_API_CRUD", "arch": "FastAPI_Pydantic_SQLite"},
    {"prompt": "API de réservation de salles de réunion et gestion des créneaux horaires", "domain": "Facility Management", "task_type": "REST_API_CRUD", "arch": "FastAPI_Pydantic_SQLite"},
    {"prompt": "Système de suivi de flotte de véhicules avec trajets et entretiens", "domain": "Logistique", "task_type": "REST_API_CRUD", "arch": "FastAPI_Pydantic_SQLite"},
    {"prompt": "API de suivi de recrutement et gestion des candidatures RH", "domain": "Ressources Humaines", "task_type": "REST_API_CRUD", "arch": "FastAPI_Pydantic_SQLite"},
    {"prompt": "Développer un microservice de facturation et de devis clients", "domain": "Finance", "task_type": "REST_API_CRUD", "arch": "FastAPI_Pydantic_SQLite"},
    {"prompt": "API REST pour gérer des tâches, projets et jalons avec alertes", "domain": "Gestion de Projet", "task_type": "REST_API_CRUD", "arch": "FastAPI_Pydantic_SQLite"},
    {"prompt": "Backend de gestion hospitalière avec patients, lits et rendez-vous", "domain": "Santé", "task_type": "REST_API_CRUD", "arch": "FastAPI_Pydantic_SQLite"},
    
    # Requêtes Web Showcase / Front-end
    {"prompt": "Créer un site web moderne pour une agence digitale avec hero banner et portfolio", "domain": "Web & Services Cloud", "task_type": "WEB_SHOWCASE", "arch": "FastAPI_HTML5_VanillaCSS"},
    {"prompt": "Site vitrine interactif pour un cabinet de conseil avec formulaire de devis", "domain": "Services Professionnels", "task_type": "WEB_SHOWCASE", "arch": "FastAPI_HTML5_VanillaCSS"},
    {"prompt": "Landing page de présentation produit avec call to action et témoignages clients", "domain": "Marketing", "task_type": "WEB_SHOWCASE", "arch": "FastAPI_HTML5_VanillaCSS"},
    {"prompt": "Site web portfolio responsive en Vanilla CSS avec mode sombre et grille de projets", "domain": "Design & Portfolio", "task_type": "WEB_SHOWCASE", "arch": "FastAPI_HTML5_VanillaCSS"},
    {"prompt": "Site vitrine pour restaurant gastronomique avec menu en ligne et contact", "domain": "Restauration", "task_type": "WEB_SHOWCASE", "arch": "FastAPI_HTML5_VanillaCSS"},
    {"prompt": "Interface web de présentation pour startup technologique avec pricing table", "domain": "Technologie", "task_type": "WEB_SHOWCASE", "arch": "FastAPI_HTML5_VanillaCSS"},
    {"prompt": "Site web pour agence immobilière avec catalogue de biens et fiche de visite", "domain": "Immobilier", "task_type": "WEB_SHOWCASE", "arch": "FastAPI_HTML5_VanillaCSS"},
    {"prompt": "Portail web communautaire pour club sportif avec actualités et événements", "domain": "Sport & Loisirs", "task_type": "WEB_SHOWCASE", "arch": "FastAPI_HTML5_VanillaCSS"},
]


def train_and_save():
    print("=" * 60)
    print(" Entraînement du Modèle IA Propre (Multi-Agents Software)")
    print("=" * 60)

    # Fusionner les exemples du fichier JSON s'il existe
    data_list = list(TRAINING_DATASET)
    if DATA_PATH.exists():
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            sample_data = json.load(f)
            for item in sample_data:
                data_list.append({
                    "prompt": item["prompt"],
                    "domain": item.get("domain", "Général"),
                    "task_type": item.get("task_type", "REST_API_CRUD"),
                    "arch": item.get("architecture_pattern", "FastAPI_Pydantic_SQLite")
                })

    prompts = [d["prompt"] for d in data_list]
    task_types = [d["task_type"] for d in data_list]
    archs = [d["arch"] for d in data_list]

    print(f"[*] Taille du jeu d'entraînement : {len(prompts)} requêtes étiquetées")

    model = SoftwareClassifierModel()
    model.fit(prompts, task_types, archs)

    # Évaluation
    predictions = [model.predict(p)["predicted_task_type"] for p in prompts]
    acc = accuracy_score(task_types, predictions)
    print(f"[+] Exactitude sur données d'entraînement (Accuracy) : {acc * 100:.2f} %")
    print("\n[+] Rapport de classification :\n")
    print(classification_report(task_types, predictions))

    # Sauvegarde du modèle sérialisé
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    print(f"[✓] Modèle sauvegardé avec succès dans : {MODEL_PATH}")

    # Test d'inférence direct
    test_cases = [
        "Créer une API de gestion des notes et étudiants",
        "Créer un site web vitrine avec hero section pour une agence d'architecture",
        "Système de catalogue de produits e-commerce avec inventaire"
    ]
    print("\n[*] Tests d'inférence rapide :")
    for t in test_cases:
        res = model.predict(t)
        print(f" -> '{t[:40]}...' => Task: {res['predicted_task_type']} (Confiance: {res['confidence'] * 100:.1f}%), Arch: {res['predicted_architecture']}")


if __name__ == "__main__":
    train_and_save()
