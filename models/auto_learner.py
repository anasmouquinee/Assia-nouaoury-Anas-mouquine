"""Moteur d'auto-apprentissage et d'évaluation continue (Continuous Active Learning & Benchmark).

Génère des requêtes logicielles diversifiées (synthétiques ou via Google Gemini API),
évalue l'alignement et l'exactitude de l'usine logicielle multi-agents,
et ré-entraîne le modèle local Scikit-Learn lorsque des écarts ou incertitudes sont détectés.
"""
from __future__ import annotations

import json
import logging
import os
import random
import time
import urllib.request
import urllib.error
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import joblib

from models.orchestrator import MultiAgentOrchestrator
from models.classifier import SoftwareClassifierModel
from models.runtime_paths import get_bundle_root

logger = logging.getLogger(__name__)

BASE_DIR = get_bundle_root()
DATA_DIR = BASE_DIR / "data"
ACTIVE_SAMPLES_FILE = DATA_DIR / "sample" / "active_learning_samples.json"
ACTIVE_HISTORY_FILE = DATA_DIR / "active_learning_history.json"
MODEL_PATH = BASE_DIR / "models" / "software_model.joblib"


def _load_env_if_exists() -> None:
    env_file = BASE_DIR / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ[k.strip()] = v.strip()


_load_env_if_exists()


@dataclass
class PromptSample:
    prompt: str
    expected_archetype: str
    expected_domain: str
    source: str = "synthetic"
    difficulty: str = "standard"


@dataclass
class EvaluationResult:
    iteration: int
    timestamp: str
    prompt: str
    source: str
    expected_archetype: str
    predicted_archetype: str
    expected_domain: str
    predicted_domain: str
    confidence: float
    archetype_match: bool
    domain_match: bool
    pytest_status: str
    owasp_score: int
    alignment_score: float
    status: str
    retrained: bool
    details: str


class AutoLearningEngine:
    """Superviseur d'auto-évaluation et de ré-entraînement continu pour le studio multi-agents."""

    SYNTHETIC_TEMPLATES: Dict[str, List[Dict[str, Any]]] = {
        "ALGO_COMPUTE": [
            {"template": "create a python algorithm to sort a list using quicksort with pivot selection", "domain": "Algorithmes & Calcul Haute Performance"},
            {"template": "implémenter l'algorithme de tri à bulles (bubble sort) en Python avec comptage d'opérations", "domain": "Algorithmes & Calcul Haute Performance"},
            {"template": "write a python program to calculate prime numbers up to N using sieve of Eratosthenes", "domain": "Algorithmes & Calcul Haute Performance"},
            {"template": "développer un module de tri fusion (merge sort) avec mesure du temps d'exécution en ms", "domain": "Algorithmes & Calcul Haute Performance"},
            {"template": "calculer la suite de Fibonacci jusqu'au terme N par programmation dynamique mémoïsée", "domain": "Algorithmes & Calcul Haute Performance"},
            {"template": "implement binary search algorithm in python for sorted integer arrays", "domain": "Algorithmes & Calcul Haute Performance"},
            {"template": "algorithme de recherche du plus court chemin de Dijkstra avec tas binaire", "domain": "Algorithmes & Calcul Haute Performance"},
            {"template": "résoudre le problème du sac à dos 0/1 par programmation dynamique", "domain": "Algorithmes & Calcul Haute Performance"},
            {"template": "create an algorithm to detect cycles in a directed graph using DFS", "domain": "Algorithmes & Calcul Haute Performance"},
            {"template": "calculer la distance d'édition de Levenshtein entre deux chaînes de caractères", "domain": "Algorithmes & Calcul Haute Performance"},
        ],
        "INTERACTIVE_CALCULATOR": [
            {"template": "make a calculatrice", "domain": "Calcul & Moteur Mathématique"},
            {"template": "make a calculator", "domain": "Calcul & Moteur Mathématique"},
            {"template": "create an interactive digital calculator web app with arithmetic buttons", "domain": "Calcul & Moteur Mathématique"},
            {"template": "créer une calculatrice en ligne pour évaluer des expressions mathématiques", "domain": "Calcul & Moteur Mathématique"},
            {"template": "calculatrice avec pavé tactile et historique des calculs", "domain": "Calcul & Moteur Mathématique"},
            {"template": "build an online arithmetic calculator with plus minus multiply divide", "domain": "Calcul & Moteur Mathématique"},
            {"template": "faire une calculatrice", "domain": "Calcul & Moteur Mathématique"},
            {"template": "web calculator tool to compute mathematical operations safely", "domain": "Calcul & Moteur Mathématique"},
            {"template": "créer un outil de calcul arithmétique", "domain": "Calcul & Moteur Mathématique"},
            {"template": "build a financial loan and mortgage payment calculator", "domain": "Calcul & Moteur Mathématique"},
        ],
        "INTERACTIVE_TODO": [
            {"template": "make a todo list app", "domain": "Productivité & Gestion de Tâches"},
            {"template": "créer une application de gestion de tâches et todo list", "domain": "Productivité & Gestion de Tâches"},
            {"template": "build a task manager with priorities and filter status", "domain": "Productivité & Gestion de Tâches"},
            {"template": "gestionnaire de tâches interactif avec priorités et filtres", "domain": "Productivité & Gestion de Tâches"},
            {"template": "todo app with add toggle delete and search", "domain": "Productivité & Gestion de Tâches"},
            {"template": "créer une checklist kanban pour organiser ses tâches", "domain": "Productivité & Gestion de Tâches"},
            {"template": "interactive task tracker with due dates and priority badges", "domain": "Productivité & Gestion de Tâches"},
        ],
        "SQL_RELATIONAL": [
            {"template": "make a tool to query sqlite database and show tables with 3NF relational schema", "domain": "Bases de Données Relationnelles & SQL"},
            {"template": "créer une console interactive pour exécuter des requêtes SQL SELECT sur SQLite", "domain": "Bases de Données Relationnelles & SQL"},
            {"template": "build an SQLite relational database query tool with foreign keys and schema explorer", "domain": "Bases de Données Relationnelles & SQL"},
            {"template": "développer une interface pour interroger une base relationnelle SQLite normalisée 3NF", "domain": "Bases de Données Relationnelles & SQL"},
            {"template": "créer un schéma SQL avec tables etudiant, cours et notes reliées par clés étrangères", "domain": "Bases de Données Relationnelles & SQL"},
            {"template": "execute SQL queries on student grades database with GROUP BY and AVG aggregation", "domain": "Bases de Données Relationnelles & SQL"},
            {"template": "modéliser une base relationnelle SQLite pour bibliothèque avec livres et emprunts en 3NF", "domain": "Bases de Données Relationnelles & SQL"},
            {"template": "SQL query studio to inspect tables, run joins and export query records", "domain": "Bases de Données Relationnelles & SQL"},
        ],
        "DATASET_ANALYZER": [
            {"template": "make a website for calculating total of lines in a dataset with CSV preview", "domain": "Data Science & Analyse de Données"},
            {"template": "build a web app to count total rows, empty lines and words in a dataset", "domain": "Data Science & Analyse de Données"},
            {"template": "développer une application web pour importer un dataset et calculer le nombre de lignes", "domain": "Data Science & Analyse de Données"},
            {"template": "create a CSV dataset line counter and data quality checker with live metrics", "domain": "Data Science & Analyse de Données"},
            {"template": "build a website for counting words and characters in text documents", "domain": "Data Science & Analyse de Données"},
            {"template": "outil web pour analyser un jeu de données tabulaire avec métriques de colonnes et lignes", "domain": "Data Science & Analyse de Données"},
            {"template": "dataset row counter and line statistics calculator with preview table", "domain": "Data Science & Analyse de Données"},
        ],
        "REST_API_CRUD": [
            {"template": "créer une API REST FastAPI de gestion des étudiants avec notes et filières", "domain": "Système d'Information Universitaire"},
            {"template": "build a REST API for university students with gpa calculation and courses", "domain": "Système d'Information Universitaire"},
            {"template": "créer une API de gestion de stock e-commerce avec produits et seuils d'alerte", "domain": "Commerce & Gestion de Stocks"},
            {"template": "build an inventory management system with products and suppliers", "domain": "Commerce & Gestion de Stocks"},
            {"template": "créer une API de bibliothèque avec gestion des livres, adhérents et emprunts", "domain": "Culture & Gestion de Bibliothèque"},
            {"template": "build a REST API for veterinary clinic with animals, appointments and vaccines", "domain": "Santé & Soins Médicaux"},
            {"template": "créer une API de réservation de chambres d'hôtel avec dates et disponibilités", "domain": "Hôtellerie & Tourisme"},
            {"template": "build a task management API with priorities and due dates", "domain": "Productivité & Gestion de Tâches"},
        ],
        "WEB_SHOWCASE": [
            {"template": "créer un site web vitrine moderne avec section hero pour une agence digitale", "domain": "Web & Communication Digitale"},
            {"template": "build an interactive showcase website for a tech startup with team and contact form", "domain": "Web & Communication Digitale"},
            {"template": "site internet élégant pour restaurant gastronomique avec menu et réservation", "domain": "Restauration & Gastronomie"},
            {"template": "portfolio interactif pour architecte avec galerie de projets et formulaire", "domain": "Web & Communication Digitale"},
        ],
        "PHOTO_CAROUSEL": [
            {"template": "créer un carrousel photo interactif en plein écran avec lecture automatique", "domain": "Photographie & Médias Numériques"},
            {"template": "build a responsive photo carousel web app with thumbnails and keyboard controls", "domain": "Photographie & Médias Numériques"},
            {"template": "galerie vidéo 4K en carrousel avec lecteur MP4 et miniatures poster", "domain": "Photographie & Médias Numériques"},
            {"template": "interactive video carousel slider with MP4 playback and dark gallery theme", "domain": "Photographie & Médias Numériques"},
        ],
        "WEATHER_DASHBOARD": [
            {"template": "tableau de bord météo interactif avec prévisions sur 5 jours par ville", "domain": "Météorologie & Climat"},
            {"template": "build a weather dashboard showing humidity, wind speed, and 5-day forecast", "domain": "Météorologie & Climat"},
            {"template": "application bulletin météo multi-villes avec recherche et température", "domain": "Météorologie & Climat"},
        ],
        "COUNTDOWN_POMODORO": [
            {"template": "minuteur Pomodoro interactif avec cycles travail 25 minutes et pauses", "domain": "Productivité & Gestion du Temps"},
            {"template": "build a Pomodoro focus timer web app with session history and break countdown", "domain": "Productivité & Gestion du Temps"},
            {"template": "chronomètre de productivité avec historique des sessions focus validées", "domain": "Productivité & Gestion du Temps"},
        ],
        "ECOMMERCE_CATALOG": [
            {"template": "boutique e-commerce interactive avec catalogue produits, panier et validation de commande", "domain": "Commerce & Vente en Ligne"},
            {"template": "build an online store web app with product catalog grid and sliding shopping cart", "domain": "Commerce & Vente en Ligne"},
            {"template": "magasin en ligne moderne avec filtrage par catégorie et calcul total panier", "domain": "Commerce & Vente en Ligne"},
        ],
        "QUIZ_APP": [
            {"template": "application de quiz interactif QCM avec score en temps réel et explications", "domain": "Éducation & Quiz Interactif"},
            {"template": "build a web trivia quiz app with multiple choice questions and instant grading", "domain": "Éducation & Quiz Interactif"},
            {"template": "questionnaire pédagogique interactif avec barre de score et correction détaillée", "domain": "Éducation & Quiz Interactif"},
        ],
    }

    def __init__(self, orchestrator: Optional[MultiAgentOrchestrator] = None):
        self.orchestrator = orchestrator or MultiAgentOrchestrator(max_retries=2)
        self.history: List[Dict[str, Any]] = self._load_history()
        self.active_samples: List[Dict[str, Any]] = self._load_active_samples()

    def _load_history(self) -> List[Dict[str, Any]]:
        if ACTIVE_HISTORY_FILE.exists():
            try:
                return json.loads(ACTIVE_HISTORY_FILE.read_text(encoding="utf-8"))
            except Exception:
                return []
        return []

    def _save_history(self) -> None:
        try:
            ACTIVE_HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
            ACTIVE_HISTORY_FILE.write_text(json.dumps(self.history, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception as e:
            logger.error(f"Erreur lors de la sauvegarde de l'historique : {e}")

    def _load_active_samples(self) -> List[Dict[str, Any]]:
        if ACTIVE_SAMPLES_FILE.exists():
            try:
                return json.loads(ACTIVE_SAMPLES_FILE.read_text(encoding="utf-8"))
            except Exception:
                return []
        return []

    def _save_active_samples(self) -> None:
        try:
            ACTIVE_SAMPLES_FILE.parent.mkdir(parents=True, exist_ok=True)
            ACTIVE_SAMPLES_FILE.write_text(json.dumps(self.active_samples, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception as e:
            logger.error(f"Erreur lors de la sauvegarde des échantillons actifs : {e}")

    def generate_prompt_synthetic(self) -> PromptSample:
        """Génère un prompt réaliste ou adversarial par tirage stochastique."""
        archetype = random.choice(list(self.SYNTHETIC_TEMPLATES.keys()))
        candidates = self.SYNTHETIC_TEMPLATES[archetype]
        item = random.choice(candidates)

        prompt_text = item["template"]
        domain = item["domain"]

        # Variations stochastiques (bilingue, bruitage naturel, reformulation)
        prefixes_en = ["Please ", "I need you to ", "Help me ", "Can you ", ""]
        prefixes_fr = ["SVP ", "Je veux ", "Merci de ", "Peux-tu ", ""]

        fr_cues = ("créer", "développer", "implémenter", "calculer", "résoudre", "tableau", "boutique", "minuteur", "application", "galerie", "gestionnaire", "site ", "portfolio", "faire ", "magasin", "chronomètre")
        if any(c in prompt_text.lower() for c in fr_cues) or any(acc in prompt_text for acc in "éèêàùç"):
            prefix = random.choice(prefixes_fr)
        else:
            prefix = random.choice(prefixes_en)

        final_prompt = f"{prefix}{prompt_text}".strip()
        difficulty = "adversarial" if len(final_prompt.split()) > 15 or "with" in final_prompt else "standard"

        return PromptSample(
            prompt=final_prompt,
            expected_archetype=archetype,
            expected_domain=domain,
            source="synthetic_adversarial",
            difficulty=difficulty
        )

    def generate_prompt_with_gemini(self, api_key: str) -> PromptSample:
        """Appelle l'API Google Gemini pour générer un prompt de test complexe et non vu."""
        target_archetype = random.choice([
            "ALGO_COMPUTE",
            "SQL_RELATIONAL",
            "REST_API_CRUD",
            "DATASET_ANALYZER",
            "WEB_SHOWCASE",
            "INTERACTIVE_CALCULATOR",
            "INTERACTIVE_TODO",
            "PHOTO_CAROUSEL",
            "WEATHER_DASHBOARD",
            "COUNTDOWN_POMODORO",
            "ECOMMERCE_CATALOG",
            "QUIZ_APP",
        ])

        archetype_descriptions = {
            "INTERACTIVE_CALCULATOR": "Interactive arithmetic, mortgage loan, BMI health, or unit conversion calculators (English or French).",
            "INTERACTIVE_TODO": "Interactive task managers, todo lists, Kanban sprint boards (English or French).",
            "DATASET_ANALYZER": "CSV/data file line counters, dataset inspectors, row count analysis tools (English or French).",
            "ALGO_COMPUTE": "Pure Python algorithmic problems, sorting, search, dynamic programming (English or French).",
            "SQL_RELATIONAL": "SQLite 3NF relational database schema design, interactive SQL query console, foreign keys (English or French).",
            "REST_API_CRUD": "FastAPI REST API services with Pydantic and SQLite persistence (English or French).",
            "WEB_SHOWCASE": "Modern showcase landing pages, agency portfolios, restaurant showcase websites (English or French).",
            "PHOTO_CAROUSEL": "Interactive photo or video carousel gallery sliders with autoplay and fullscreen (English or French).",
            "WEATHER_DASHBOARD": "Weather forecast dashboards showing temperature, wind, humidity by city (English or French).",
            "COUNTDOWN_POMODORO": "Pomodoro focus timers and countdown clocks with work/break cycles (English or French).",
            "ECOMMERCE_CATALOG": "Online storefronts with product catalog grid and interactive shopping cart (English or French).",
            "QUIZ_APP": "Interactive multiple-choice quiz and trivia evaluation web apps (English or French).",
        }

        desc = archetype_descriptions.get(target_archetype, "")
        instruction = (
            f"You are a test dataset generator for an autonomous software engineering factory. "
            f"Generate a single natural, realistic developer prompt that asks to build a software project. "
            f"Target archetype: '{target_archetype}'. "
            f"Archetype details: {desc} "
            f"You may formulate the prompt in English or French, short or detailed, with realistic user phrasing. "
            f"Respond STRICTLY with a valid JSON object with keys: "
            f"'prompt' (the developer request string), 'expected_archetype' (must be exactly '{target_archetype}'), "
            f"'expected_domain' (a short domain name e.g. 'Calcul & Moteur Mathématique', 'Bases de Données Relationnelles & SQL', etc.)."
        )

        payload = {
            "contents": [{
                "parts": [{"text": instruction}]
            }],
            "generationConfig": {
                "temperature": 0.9,
                "maxOutputTokens": 300,
                "responseMimeType": "application/json"
            }
        }

        # Cascade de modèles officiels compatibles Gemini Flash
        candidate_models = [
            "gemini-3.5-flash",
            "models/gemini-3.5-flash",
            "gemini-3.8-flash",
            "models/gemini-3.8-flash",
            "gemini-3.5-flash-lite",
        ]

        for model_name in candidate_models:
            model_path = model_name if model_name.startswith("models/") else f"models/{model_name}"
            url = f"https://generativelanguage.googleapis.com/v1beta/{model_path}:generateContent?key={api_key}"
            try:
                req = urllib.request.Request(
                    url,
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST"
                )
                with urllib.request.urlopen(req, timeout=15) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    raw_text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
                    parsed = json.loads(raw_text)

                    return PromptSample(
                        prompt=parsed.get("prompt", "make an interactive calculator"),
                        expected_archetype=parsed.get("expected_archetype", target_archetype),
                        expected_domain=parsed.get("expected_domain", "Ingénierie Logicielle"),
                        source=f"gemini_api ({model_name})",
                        difficulty="adversarial_ai"
                    )
            except Exception as e:
                logger.warning(f"Modèle {model_name} non joignable ({e}). Tentative suivante...")
                continue

        # Si tous les modèles Gemini échouent ou timeout
        logger.warning("Tous les modèles Gemini ont échoué. Repli vers le générateur synthétique.")
        sample = self.generate_prompt_synthetic()
        sample.source = "synthetic_fallback"
        return sample

    def generate_prompt(self, mode: str = "synthetic", gemini_api_key: Optional[str] = None) -> PromptSample:
        """Génère un prompt selon le mode spécifié."""
        key = gemini_api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        if mode == "gemini" and key:
            return self.generate_prompt_with_gemini(key)
        return self.generate_prompt_synthetic()

    def evaluate_studio_run(self, sample: PromptSample, state: Dict[str, Any]) -> EvaluationResult:
        """Évalue rigoureusement la réponse de l'usine logicielle par rapport au besoin."""
        cadrage = state.get("cadrage", {})
        predicted_archetype = cadrage.get("type_projet", "")
        predicted_domain = cadrage.get("domain", "")
        confidence = float(cadrage.get("confidence", 0.95))

        # Normalisation des archétypes pour comparaison (couvre les 12 archétypes)
        archetype_mapping = {
            "algo_compute": "ALGO_COMPUTE",
            "algo": "ALGO_COMPUTE",
            "sql_relational": "SQL_RELATIONAL",
            "sql": "SQL_RELATIONAL",
            "dataset_analyzer": "DATASET_ANALYZER",
            "api": "REST_API_CRUD",
            "rest_api_crud": "REST_API_CRUD",
            "website": "WEB_SHOWCASE",
            "web_showcase": "WEB_SHOWCASE",
            "calculator": "INTERACTIVE_CALCULATOR",
            "interactive_calculator": "INTERACTIVE_CALCULATOR",
            "todo": "INTERACTIVE_TODO",
            "interactive_todo": "INTERACTIVE_TODO",
            "carousel": "PHOTO_CAROUSEL",
            "photo_carousel": "PHOTO_CAROUSEL",
            "weather": "WEATHER_DASHBOARD",
            "weather_dashboard": "WEATHER_DASHBOARD",
            "pomodoro": "COUNTDOWN_POMODORO",
            "countdown_pomodoro": "COUNTDOWN_POMODORO",
            "ecommerce": "ECOMMERCE_CATALOG",
            "ecommerce_catalog": "ECOMMERCE_CATALOG",
            "quiz": "QUIZ_APP",
            "quiz_app": "QUIZ_APP",
        }
        normalized_pred = archetype_mapping.get(predicted_archetype, predicted_archetype.upper())
        normalized_exp = archetype_mapping.get(sample.expected_archetype, sample.expected_archetype.upper())

        archetype_match = (normalized_pred == normalized_exp)

        # Validation des tests et de la sécurité
        pytest_status = state.get("test_results", {}).get("status", "FAIL")
        pytest_passed = (pytest_status == "PASS")
        owasp_score = int(state.get("security_audit", {}).get("owasp_score", 0))

        # Détection d'hallucinations d'entités (ex: "Python" ou "Tool" en entité CRUD)
        entities = cadrage.get("entities", [])
        entity_names = [e.get("class_name", "").lower() for e in entities]
        has_hallucination = any(bad in entity_names for bad in ["python", "tool", "tools", "write", "build", "make"])

        # Calcul du score d'alignement global (0.0 à 1.0)
        score = 0.0
        if archetype_match:
            score += 0.50
        if pytest_passed:
            score += 0.25
        if owasp_score == 100:
            score += 0.25
        if has_hallucination:
            score = max(0.0, score - 0.40)

        exp_dom_low = sample.expected_domain.strip().lower()
        pred_dom_low = predicted_domain.strip().lower()
        domain_match = bool(
            exp_dom_low and pred_dom_low and (exp_dom_low in pred_dom_low or pred_dom_low in exp_dom_low)
        )

        status_label = "EXCELLENT" if score >= 0.95 else ("ACCEPTABLE" if score >= 0.70 else "MISALIGNED")

        details_parts = []
        if archetype_match:
            details_parts.append(f"Archétype validé ({normalized_pred})")
        else:
            details_parts.append(f"Écart archétype : attendu={normalized_exp}, prédit={normalized_pred}")

        if pytest_passed:
            details_parts.append("Tests pytest OK")
        else:
            details_parts.append("Échec tests pytest")

        if owasp_score == 100:
            details_parts.append("Audit OWASP 100/100")
        else:
            details_parts.append(f"Audit OWASP {owasp_score}/100")

        return EvaluationResult(
            iteration=len(self.history) + 1,
            timestamp=datetime.now(timezone.utc).strftime("%H:%M:%S"),
            prompt=sample.prompt,
            source=sample.source,
            expected_archetype=normalized_exp,
            predicted_archetype=normalized_pred,
            expected_domain=sample.expected_domain,
            predicted_domain=predicted_domain,
            confidence=round(confidence, 3),
            archetype_match=archetype_match,
            domain_match=domain_match,
            pytest_status=pytest_status,
            owasp_score=owasp_score,
            alignment_score=round(score, 3),
            status=status_label,
            retrained=False,
            details=" | ".join(details_parts)
        )

    def retrain_if_needed(self, eval_result: EvaluationResult) -> bool:
        """Déclenche le ré-entraînement dédupliqué du modèle 4 têtes uniquement en cas d'écart/doute ML (routage, domaine ou confiance < 0.55) avec garde holdout."""
        needs_ml_retrain = (
            not eval_result.archetype_match
            or not eval_result.domain_match
            or float(eval_result.confidence) < 0.55
        )
        if needs_ml_retrain:
            arch_mapping = {
                "ALGO_COMPUTE": "Python_Algorithmic_Module",
                "SQL_RELATIONAL": "SQLite_3NF_Relational_Schema",
                "DATASET_ANALYZER": "FastAPI_DatasetEngine_VanillaUI",
                "INTERACTIVE_CALCULATOR": "FastAPI_MathEngine_VanillaUI",
                "INTERACTIVE_TODO": "FastAPI_Pydantic_VanillaUI",
                "WEB_SHOWCASE": "FastAPI_HTML5_VanillaCSS",
                "REST_API_CRUD": "FastAPI_Pydantic_SQLite",
                "PHOTO_CAROUSEL": "FastAPI_MediaCarousel_VanillaUI",
                "WEATHER_DASHBOARD": "FastAPI_WeatherDashboard_VanillaUI",
                "COUNTDOWN_POMODORO": "FastAPI_TimerPomodoro_VanillaUI",
                "ECOMMERCE_CATALOG": "FastAPI_EcommerceCart_VanillaUI",
                "QUIZ_APP": "FastAPI_QuizEngine_VanillaUI",
            }
            try:
                from scripts.train import (
                    load_all_datasets,
                    evaluate_holdout,
                    _load_holdout_keys,
                    _normalize_key,
                    infer_capabilities_and_security,
                    canonicalize_domain,
                )

                norm_key = _normalize_key(eval_result.prompt)
                holdout_keys = _load_holdout_keys()
                inferred_caps, inferred_sec = infer_capabilities_and_security(
                    eval_result.prompt, eval_result.expected_archetype
                )
                canon_dom = canonicalize_domain(
                    eval_result.expected_domain, eval_result.prompt, eval_result.expected_archetype
                )

                # Ne jamais injecter un prompt du jeu holdout ni le placeholder synthétique
                if norm_key and norm_key not in holdout_keys and "cryptic exotic edge case" not in norm_key:
                    new_sample = {
                        "prompt": eval_result.prompt,
                        "task_type": eval_result.expected_archetype,
                        "architecture_pattern": arch_mapping.get(eval_result.expected_archetype, "FastAPI_Pydantic_SQLite"),
                        "domain": canon_dom,
                        "capabilities": inferred_caps,
                        "security_tier": inferred_sec,
                        "timestamp": eval_result.timestamp,
                    }
                    # Déduplication stricte avant ajout
                    existing_idx = next(
                        (i for i, it in enumerate(self.active_samples) if _normalize_key(it.get("prompt", "")) == norm_key),
                        None,
                    )
                    if existing_idx is not None:
                        self.active_samples[existing_idx] = new_sample
                    else:
                        self.active_samples.append(new_sample)
                    self._save_active_samples()

                # Évaluer la référence holdout avant écrasement
                prev_model = None
                if MODEL_PATH.exists():
                    try:
                        prev_model = joblib.load(MODEL_PATH)
                    except Exception:
                        prev_model = None
                if prev_model is None:
                    prev_model = getattr(getattr(self.orchestrator, "analyste", None), "model", None)

                prev_metrics = evaluate_holdout(prev_model, use_analyste=False) if prev_model is not None else None

                # Ré-entraînement complet avec pondération sample_weight sans clonage physique
                meta = load_all_datasets(
                    include_active_samples=False,
                    extra_samples=self.active_samples,
                    return_metadata=True,
                )
                candidate = SoftwareClassifierModel(
                    ngram_range=(1, 3),
                    sublinear_tf=True,
                    c_param=3.0,
                    max_features=25000,
                )
                candidate.fit(
                    prompts=meta["prompts"],
                    task_types=meta["task_types"],
                    archs=meta["archs"],
                    sec_prompts=meta["sec_prompts"],
                    sec_labels=meta["sec_labels"],
                    domains=meta["domains"],
                    capabilities=meta["capabilities"],
                    sample_weight=meta["sample_weight"],
                    sec_sample_weight=meta["sec_sample_weight"],
                )

                new_metrics = evaluate_holdout(candidate, use_analyste=False)
                if prev_metrics and prev_metrics.get("total", 0) > 0:
                    acc_regressed = new_metrics["model_acc"] + 1e-6 < prev_metrics["model_acc"]
                    f1_regressed = new_metrics["model_f1"] + 1e-6 < prev_metrics["model_f1"]
                    if acc_regressed or f1_regressed:
                        logger.warning(
                            "Garde holdout déclenchée : annulation du ré-entraînement "
                            f"(acc {prev_metrics['model_acc']*100:.2f}%->{new_metrics['model_acc']*100:.2f}%, "
                            f"f1 {prev_metrics['model_f1']*100:.2f}%->{new_metrics['model_f1']*100:.2f}%)."
                        )
                        eval_result.retrained = False
                        eval_result.details += " | ⛔ Rollback holdout (non-régression)"
                        return False

                MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
                joblib.dump(candidate, MODEL_PATH)
                if hasattr(self.orchestrator, "analyste") and self.orchestrator.analyste is not None:
                    self.orchestrator.analyste.model = candidate
                eval_result.retrained = True
                eval_result.details += (
                    f" | 🔄 Modèle 4 têtes ré-entraîné "
                    f"(holdout={new_metrics.get('model_acc', 0.0)*100:.1f}%)"
                )
                return True
            except Exception as e:
                logger.error(f"Échec du ré-entraînement automatique : {e}")
                eval_result.details += f" | Erreur ré-entraînement: {e}"
                return False
        return False

    def run_cycle(self, mode: str = "synthetic", gemini_api_key: Optional[str] = None) -> Tuple[EvaluationResult, Dict[str, Any]]:
        """Exécute un cycle complet : Génération -> Inférence -> Évaluation -> Ré-entraînement."""
        sample = self.generate_prompt(mode=mode, gemini_api_key=gemini_api_key)
        state = self.orchestrator.run(user_prompt=sample.prompt, project_name="")
        eval_result = self.evaluate_studio_run(sample, state)

        # Déclenchement automatique de l'apprentissage si nécessaire
        self.retrain_if_needed(eval_result)

        # Persistance de l'historique
        record = asdict(eval_result)
        self.history.append(record)
        self._save_history()

        summary = self.get_summary_metrics()
        return eval_result, summary

    def get_summary_metrics(self) -> Dict[str, Any]:
        """Calcule les métriques consolidées sur l'ensemble des essais."""
        if not self.history:
            return {
                "total_tries": 0,
                "accuracy_rate": 100.0,
                "pytest_pass_rate": 100.0,
                "avg_owasp_score": 100.0,
                "avg_alignment": 1.0,
                "retraining_count": 0,
                "active_samples_count": len(self.active_samples)
            }

        n = len(self.history)
        archetype_matches = sum(1 for h in self.history if h.get("archetype_match"))
        pytest_passes = sum(1 for h in self.history if h.get("pytest_status") == "PASS")
        total_owasp = sum(h.get("owasp_score", 100) for h in self.history)
        total_align = sum(h.get("alignment_score", 1.0) for h in self.history)
        retrains = sum(1 for h in self.history if h.get("retrained"))

        return {
            "total_tries": n,
            "accuracy_rate": round((archetype_matches / n) * 100.0, 1),
            "pytest_pass_rate": round((pytest_passes / n) * 100.0, 1),
            "avg_owasp_score": round(total_owasp / n, 1),
            "avg_alignment": round(total_align / n, 3),
            "retraining_count": retrains,
            "active_samples_count": len(self.active_samples)
        }

