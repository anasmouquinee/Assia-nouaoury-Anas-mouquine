"""Suite de tests de non-régression validant la génération des 6 archétypes logiciels.
Vérifie que chaque besoin métier produit l'architecture logicielle, le code FastAPI et l'interface adéquats.
"""
from __future__ import annotations

import ast
import pytest
from models.orchestrator import MultiAgentOrchestrator


@pytest.fixture(scope="module")
def orchestrator():
    return MultiAgentOrchestrator(max_retries=1)


ARCHETYPE_TEST_CASES = [
    (
        "dataset_analyzer",
        "make a website for calculating total of lignes in a dataset",
        "dataset_analyzer",
        "Data Science & Analyse de Données",
        "Analyseur de Datasets & Compteur de Lignes",
        ["total_lignes", "lignes_non_vides", "colonnes_estimees"]
    ),
    (
        "calculator",
        "créer une calculatrice en ligne pour calculer des expressions mathématiques",
        "calculator",
        "Calcul & Moteur Mathématique",
        "Calculatrice Interactive & Moteur Mathématique",
        ["expression", "resultat", "operation"]
    ),
    (
        "calculator_short",
        "make a calculatrice",
        "calculator",
        "Calcul & Moteur Mathématique",
        "Calculatrice Interactive & Moteur Mathématique",
        ["expression", "resultat", "operation"]
    ),
    (
        "todo",
        "créer une application de gestion de tâches et todo list avec priorités",
        "todo",
        "Productivité & Gestion de Tâches",
        "Gestionnaire de Tâches & Productivité",
        ["titre", "priorite", "statut"]
    ),
    (
        "todo_short",
        "make a todo app",
        "todo",
        "Productivité & Gestion de Tâches",
        "Gestionnaire de Tâches & Productivité",
        ["titre", "priorite", "statut"]
    ),
    (
        "photo_carousel",
        "make a photo carousel",
        "carousel",
        "Photographie & Médias Numériques",
        "Carrousel Photo Interactif & Galerie Multimédia",
        ["photos", "titre", "url"]
    ),
    (
        "video_carousel",
        "make a website for video carrousel",
        "carousel",
        "Photographie & Médias Numériques",
        "Carrousel Vidéo Interactif",
        ["videos", "titre", "url"]
    ),
    (
        "weather_dashboard",
        "interactive weather dashboard with 5-day forecast",
        "weather",
        "Météorologie & Climat",
        "Dashboard Météo Interactif",
        ["meteo", "previsions", "ville"]
    ),
    (
        "pomodoro_timer",
        "pomodoro focus timer with break cycles",
        "pomodoro",
        "Productivité & Gestion du Temps",
        "Minuteur Focus Pomodoro",
        ["pomodoro", "sessions", "nom_tache"]
    ),
    (
        "ecommerce_catalog",
        "e-commerce product catalog with interactive shopping cart",
        "ecommerce",
        "Commerce & Vente en Ligne",
        "Boutique en Ligne & Catalogue Produits",
        ["produits", "panier", "commander"]
    ),
    (
        "quiz_app",
        "interactive quiz app with score and timer",
        "quiz",
        "Éducation & Quiz Interactif",
        "Application de Quiz Interactif",
        ["quiz", "questions", "valider"]
    ),
    (
        "sql_relational",
        "concevoir une base de données relationnelle sqlite avec requêtes pour une librairie",
        "sql_relational",
        "Bases de Données Relationnelles & SQL",
        "Explorateur SQLite & Console de Requêtes SQL",
        ["table_name", "query", "colonnes"]
    ),
    (
        "algo_compute",
        "créer un algorithme python pour trier une liste avec quicksort et bubble sort",
        "algo_compute",
        "Algorithmes & Calcul Haute Performance",
        "Banc d'Essai d'Algorithmes de Tri & Complexité",
        ["quicksort", "bubblesort", "temps_execution_ms"]
    ),
    (
        "api_crud",
        "créer une API REST de gestion d animaux pour une clinique vétérinaire",
        "api",
        "Santé & Soins Médicaux",
        "Santé & Soins Médicaux - Animal",
        ["animaux", "nom", "espece"]
    ),
    (
        "finance_budget",
        "personal finance and budget expense tracker with balance calculation",
        "api",
        "Banque & Finances",
        "Banque & Finances - Depense",
        ["depenses", "montant", "categorie"]
    ),
    (
        "notes_markdown",
        "markdown note taking app with live preview and tag filters",
        "api",
        "Productivité & Prise de Notes",
        "Productivité & Prise de Notes - NoteDocument",
        ["notes", "contenu_markdown"]
    ),
    (
        "habit_tracker",
        "daily habit tracker with streak counters and progress bars",
        "api",
        "Santé, Sport & Habitudes",
        "Santé, Sport & Habitudes - Habitude",
        ["habitudes", "serie_actuelle"]
    ),
]


@pytest.mark.parametrize("case_id, prompt, expected_type, expected_domain, expected_title_substr, code_signatures", ARCHETYPE_TEST_CASES)
def test_archetype_end_to_end_generation(orchestrator, case_id, prompt, expected_type, expected_domain, expected_title_substr, code_signatures):
    state = orchestrator.run(user_prompt=prompt, project_name="")

    # 1. Vérification du Cadrage
    cadrage = state.get("cadrage", {})
    assert cadrage.get("type_projet") == expected_type, f"Échec du typage d'archétype pour {case_id}"
    assert cadrage.get("domain") == expected_domain, f"Échec de détection de domaine pour {case_id}"
    assert expected_title_substr.lower() in cadrage.get("titre", "").lower(), f"Titre incorrect pour {case_id}"

    # 2. Vérification de la validité syntaxique AST du code API généré
    api_code = state.get("api_code", {})
    assert "main.py" in api_code, "Fichier main.py manquant dans le backend généré"
    for fname, code in api_code.items():
        tree = ast.parse(code)
        assert tree is not None, f"Erreur de syntaxe dans {fname}"

    # 3. Vérification des signatures métier dans le code backend
    main_code = api_code["main.py"]
    for sig in code_signatures:
        assert sig in main_code, f"Signature '{sig}' absente du code backend {case_id}"

    # 4. Vérification de l'interface utilisateur
    ui_code = state.get("interface_code", {})
    assert "public/index.html" in ui_code, "index.html manquant"
    assert "public/styles.css" in ui_code, "styles.css manquant"
    assert "public/app.js" in ui_code, "app.js manquant"

    html = ui_code["public/index.html"]
    assert "<!DOCTYPE html>" in html
    assert "header" in html

    # 5. Validation des tests et de la sécurité OWASP
    test_results = state.get("test_results", {})
    assert test_results.get("status") == "PASS", f"Les tests unitaires ont échoué pour {case_id}"
    security_audit = state.get("security_audit", {})
    assert security_audit.get("owasp_score") == 100, f"Score OWASP inférieur à 100 pour {case_id}"
