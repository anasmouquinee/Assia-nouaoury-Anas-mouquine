"""Script d'entraînement et de sérialisation du modèle IA propre (Scikit-Learn).
Entraîne les pipelines NLP sur les 7 060 exigences FNFC/PROMISE (GitHub), les User Stories (Hugging Face)
et la banque d'ingénierie logicielle multi-domaines.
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
import pandas as pd
from sklearn.metrics import classification_report, accuracy_score

from models.classifier import SoftwareClassifierModel

DATA_DIR = BASE_DIR / "data"
EXTERNAL_DIR = DATA_DIR / "external"
SAMPLE_PATH = DATA_DIR / "sample" / "software_prompts.json"
MODEL_PATH = BASE_DIR / "models" / "software_model.joblib"


DOMAIN_CORPUS = [
    # Culture, Livres & Bibliothèques
    ("Créer une application de gestion de bibliothèque avec livres, emprunts et adhérents", "REST_API_CRUD", "FastAPI_Pydantic_SQLite"),
    ("API pour catalogue d'ouvrages littéraires, auteurs et réservations en ligne", "REST_API_CRUD", "FastAPI_Pydantic_SQLite"),
    ("Portail de médiathèque avec gestion des prêts de disques, revues et abonnés", "REST_API_CRUD", "FastAPI_Pydantic_SQLite"),
    ("Site web pour librairie indépendante avec catalogue de livres et événements", "WEB_SHOWCASE", "FastAPI_HTML5_VanillaCSS"),
    
    # Santé, Clinique, Vétérinaire & Hôpital
    ("Système de clinique vétérinaire pour animaux, consultations et vaccins", "REST_API_CRUD", "FastAPI_Pydantic_SQLite"),
    ("API de dossier médical partagé pour patients, ordonnances et médecins", "REST_API_CRUD", "FastAPI_Pydantic_SQLite"),
    ("Gestion de cabinet dentaire avec rendez-vous, soins et praticiens", "REST_API_CRUD", "FastAPI_Pydantic_SQLite"),
    ("Site vitrine pour clinique médicale privée avec formulaire de contact et équipe", "WEB_SHOWCASE", "FastAPI_HTML5_VanillaCSS"),
    
    # Tourisme, Hôtellerie & Événementiel
    ("Application hôtelière pour chambres, réservations et facturation", "REST_API_CRUD", "FastAPI_Pydantic_SQLite"),
    ("Plateforme de location saisonnière d'appartements avec calendriers et hôtes", "REST_API_CRUD", "FastAPI_Pydantic_SQLite"),
    ("Système de billetterie de festivals avec concerts, artistes et passes", "REST_API_CRUD", "FastAPI_Pydantic_SQLite"),
    ("Site web d'un hôtel de luxe avec galerie de photos et réservation", "WEB_SHOWCASE", "FastAPI_HTML5_VanillaCSS"),
    
    # Restauration & Gastronomie
    ("API de gestion de restaurant avec carte des plats, menus et commandes en salle", "REST_API_CRUD", "FastAPI_Pydantic_SQLite"),
    ("Système de livraison de repas à domicile avec livreurs, menus et restaurants", "REST_API_CRUD", "FastAPI_Pydantic_SQLite"),
    ("Site web vitrine pour un restaurant gastronomique avec menu et contact", "WEB_SHOWCASE", "FastAPI_HTML5_VanillaCSS"),
    
    # Éducation & Université
    ("Créer une API de gestion des étudiants avec notes, filières et semestres", "REST_API_CRUD", "FastAPI_Pydantic_SQLite"),
    ("Système académique pour gestion des enseignants, départements et examens", "REST_API_CRUD", "FastAPI_Pydantic_SQLite"),
    ("Portail universitaire de publication des résultats scolaires et relevés", "REST_API_CRUD", "FastAPI_Pydantic_SQLite"),
    ("Site web d'une école d'ingénieurs avec présentation des formations et admissions", "WEB_SHOWCASE", "FastAPI_HTML5_VanillaCSS"),
    
    # E-Commerce, Stocks & Logistique
    ("API de gestion de stocks avec produits, catégories et alertes de seuil", "REST_API_CRUD", "FastAPI_Pydantic_SQLite"),
    ("Système d'inventaire d'entrepôt logistique avec palettes, casiers et mouvements", "REST_API_CRUD", "FastAPI_Pydantic_SQLite"),
    ("Plateforme e-commerce pour vente en ligne de vêtements et accessoires", "REST_API_CRUD", "FastAPI_Pydantic_SQLite"),
    ("Site web vitrine pour marque de mode avec lookbook et formulaire de contact", "WEB_SHOWCASE", "FastAPI_HTML5_VanillaCSS"),
    
    # Transport & Flotte
    ("API de gestion de flotte automobile avec véhicules, conducteurs et révisions", "REST_API_CRUD", "FastAPI_Pydantic_SQLite"),
    ("Système de réservation de taxis et VTC avec courses, chauffeurs et clients", "REST_API_CRUD", "FastAPI_Pydantic_SQLite"),
    ("Site web vitrine pour agence de location de voitures de prestige", "WEB_SHOWCASE", "FastAPI_HTML5_VanillaCSS"),
    
    # Entreprise & Agences Web
    ("Créer un site web moderne pour une agence digitale avec hero banner et portfolio", "WEB_SHOWCASE", "FastAPI_HTML5_VanillaCSS"),
    ("Site vitrine interactif pour un cabinet d'avocats avec expertises et devis", "WEB_SHOWCASE", "FastAPI_HTML5_VanillaCSS"),
    ("Landing page pour startup SaaS avec fonctionnalités, tarifs et avis", "WEB_SHOWCASE", "FastAPI_HTML5_VanillaCSS"),
    ("Site portfolio pour designer graphique avec grille de projets et formulaire", "WEB_SHOWCASE", "FastAPI_HTML5_VanillaCSS"),
    ("Site web pour salle de sport avec abonnements, planning des cours et contact", "WEB_SHOWCASE", "FastAPI_HTML5_VanillaCSS"),
    ("Site vitrine pour agence immobilière avec annonces, photos et formulaire", "WEB_SHOWCASE", "FastAPI_HTML5_VanillaCSS"),
    ("Site web pour association caritative avec missions, dons et témoignages", "WEB_SHOWCASE", "FastAPI_HTML5_VanillaCSS"),
    ("Landing page pour application mobile avec liens de téléchargement et fonctionnalités", "WEB_SHOWCASE", "FastAPI_HTML5_VanillaCSS"),
    ("Site web pour salon de coiffure et beauté avec tarifs et galerie", "WEB_SHOWCASE", "FastAPI_HTML5_VanillaCSS"),
    ("Site vitrine pour entreprise de rénovation et bâtiment avec réalisations", "WEB_SHOWCASE", "FastAPI_HTML5_VanillaCSS"),
    ("Site web pour photographe professionnel avec book en ligne et contact", "WEB_SHOWCASE", "FastAPI_HTML5_VanillaCSS"),
    ("Site internet vitrine pour traiteur événementiel avec formules et devis", "WEB_SHOWCASE", "FastAPI_HTML5_VanillaCSS"),
    ("Site web pour école de musique avec cours dispensés et inscriptions", "WEB_SHOWCASE", "FastAPI_HTML5_VanillaCSS"),
    ("Landing page de lancement de produit tech avec vidéo et newsletter", "WEB_SHOWCASE", "FastAPI_HTML5_VanillaCSS"),
    ("Site vitrine pour cabinet de kinésithérapie avec soins et accès", "WEB_SHOWCASE", "FastAPI_HTML5_VanillaCSS"),
]


def load_dataset_sources():
    """Charge et agrège les données multi-sources (Local + Hugging Face + GitHub)."""
    prompts: list[str] = []
    task_types: list[str] = []
    archs: list[str] = []
    
    # 1. Corpus multi-domaines
    for p, t, a in DOMAIN_CORPUS:
        prompts.append(p)
        task_types.append(t)
        archs.append(a)

    # 2. Données de l'échantillon local
    if SAMPLE_PATH.exists():
        with open(SAMPLE_PATH, "r", encoding="utf-8") as f:
            for item in json.load(f):
                prompts.append(item["prompt"])
                task_types.append(item.get("task_type", "REST_API_CRUD"))
                archs.append(item.get("architecture_pattern", "FastAPI_Pydantic_SQLite"))

    # 3. Données Hugging Face endpoints-userstories
    hf_path = EXTERNAL_DIR / "endpoints_userstories.csv"
    if hf_path.exists():
        try:
            df_hf = pd.read_csv(hf_path, encoding="latin-1")
            for _, row in df_hf.iterrows():
                story = str(row.get("User Story", "")).strip().strip('"')
                if story and len(story) > 10:
                    prompts.append(story)
                    task_types.append("REST_API_CRUD")
                    archs.append("FastAPI_Pydantic_SQLite")
            print(f" -> Chargé {len(df_hf)} user stories depuis Hugging Face")
        except Exception as e:
            print(f" Erreur chargement Hugging Face : {e}")

    # 4. Données de sécurité FNFC (GitHub)
    fnfc_path = EXTERNAL_DIR / "fnfc_requirements.csv"
    sec_prompts: list[str] = []
    sec_labels: list[str] = []
    if fnfc_path.exists():
        try:
            df_fnfc = pd.read_csv(fnfc_path, encoding="latin-1")
            for _, row in df_fnfc.iterrows():
                text = str(row.get("text", "")).strip()
                cls = str(row.get("class", "")).strip()
                if text and len(text) > 10:
                    is_sec = "high_security_owasp" if cls == "SE" else "standard_owasp"
                    sec_prompts.append(text)
                    sec_labels.append(is_sec)
            print(f" -> Chargé {len(sec_prompts)} exigences pour la sécurité depuis FNFC GitHub")
        except Exception as e:
            print(f" Erreur chargement FNFC : {e}")

    return prompts, task_types, archs, sec_prompts, sec_labels


def train_and_save():
    print("=" * 70)
    print(" Entraînement du Modèle IA Propre Multi-Sources (Hugging Face + GitHub)")
    print("=" * 70)

    prompts, task_types, archs, sec_prompts, sec_labels = load_dataset_sources()
    print(f"[*] Volume total d'entraînement : {len(prompts)} requêtes logicielles")

    model = SoftwareClassifierModel()
    model.fit(prompts, task_types, archs, sec_prompts, sec_labels)

    # Évaluation sur le corpus applicatif
    preds = [model.predict(p)["predicted_task_type"] for p in prompts]
    acc = accuracy_score(task_types, preds)
    print(f"[+] Exactitude globale (Accuracy) : {acc * 100:.2f} %")
    print("\n[+] Rapport de classification :\n")
    print(classification_report(task_types, preds))

    # Sauvegarde
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    print(f"[✓] Modèle sérialisé sauvegardé dans : {MODEL_PATH}")

    # Tests de validation multi-domaines
    test_cases = [
        "Créer une application de gestion de bibliothèque avec livres, emprunts et adhérents",
        "Système de clinique vétérinaire pour animaux, consultations et vaccins",
        "Site web vitrine pour un restaurant gastronomique avec menu et contact",
        "API pour gestion des réservations hôtelières et chambres",
    ]
    print("\n[*] Validation d'inférence sur cas métier variés :")
    for t in test_cases:
        res = model.predict(t)
        print(f" -> '{t[:45]}...'")
        print(f"    Task: {res['predicted_task_type']} ({res['confidence']*100:.1f}%), Arch: {res['predicted_architecture']}, Sec: {res['security_tier']}")


if __name__ == "__main__":
    train_and_save()
