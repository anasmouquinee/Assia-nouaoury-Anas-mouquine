"""Générateur de dataset synthétique haute fidélité via Google Gemini API & Moteur Combinatoire.
Génère une diversité massive de requêtes logicielles pour tous les archétypes et domaines
afin d'entraîner le classifieur à une précision maximale et éliminer toute hallucination.
"""
from __future__ import annotations

import json
import logging
import os
import random
import re
import sys
import time
import urllib.request
import urllib.error
from pathlib import Path
from typing import Any, Dict, List

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_FILE = BASE_DIR / "data" / "sample" / "gemini_generated_cases.json"


def _parse_json_from_llm(raw: str) -> Any:
    """Nettoie et désérialise le JSON renvoyé par Gemini en gérant les blocs Markdown éventuels."""
    raw = raw.strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```[a-zA-Z]*\n?", "", raw)
        raw = re.sub(r"\n?```$", "", raw).strip()
    return json.loads(raw)


def load_gemini_api_key() -> str:
    env_file = BASE_DIR / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ[k.strip()] = v.strip()

    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or ""
    return key


ARCHETYPE_CONFIGS = [
    {
        "archetype": "INTERACTIVE_CALCULATOR",
        "architecture": "FastAPI_MathEngine_VanillaUI",
        "domain": "Calcul & Moteur Mathématique",
        "instructions": (
            "Generate realistic developer prompts asking for interactive calculators: "
            "arithmetic calculators, financial calculators (mortgage, loan payment, compound interest), "
            "unit converters, tips calculators, BMI/health calculators, scientific calculators, or calculettes in French. "
            "Include variations in English and French: short queries ('make a calculatrice', 'calculator', 'calculette web'), "
            "casual queries, and detailed requirement queries."
        )
    },
    {
        "archetype": "INTERACTIVE_TODO",
        "architecture": "FastAPI_Pydantic_VanillaUI",
        "domain": "Productivité & Gestion de Tâches",
        "instructions": (
            "Generate realistic developer prompts asking for todo list applications, interactive task managers, "
            "kanban sprint boards, daily task checklists, task trackers with priority tags and completion toggles. "
            "Include French and English queries: 'make a todo app', 'gestionnaire de tâches', 'kanban checklist', etc."
        )
    },
    {
        "archetype": "PHOTO_CAROUSEL",
        "architecture": "FastAPI_MediaGallery_VanillaUI",
        "domain": "Photographie & Médias Numériques",
        "instructions": (
            "Generate realistic developer prompts asking for interactive photo carousels, image sliders, "
            "and video carousels with MP4 player controls, thumbnails, autoplay, and upload forms in EN and FR."
        )
    },
    {
        "archetype": "WEATHER_DASHBOARD",
        "architecture": "FastAPI_Weather_VanillaUI",
        "domain": "Météorologie & Climat",
        "instructions": (
            "Generate realistic developer prompts asking for interactive weather dashboards with 5-day forecasts, "
            "city search, temperature, humidity, wind speed, and climate conditions in EN and FR."
        )
    },
    {
        "archetype": "COUNTDOWN_POMODORO",
        "architecture": "FastAPI_Pomodoro_VanillaUI",
        "domain": "Productivité & Gestion du Temps",
        "instructions": (
            "Generate realistic developer prompts asking for Pomodoro focus timers, study countdown stopwatches, "
            "work/break intervals, and session history tracking in EN and FR."
        )
    },
    {
        "archetype": "ECOMMERCE_CATALOG",
        "architecture": "FastAPI_ShopCart_VanillaUI",
        "domain": "Commerce & Vente en Ligne",
        "instructions": (
            "Generate realistic developer prompts asking for e-commerce product catalogs with interactive shopping cart drawers, "
            "tax/total calculation, and order checkout in EN and FR."
        )
    },
    {
        "archetype": "QUIZ_APP",
        "architecture": "FastAPI_Quiz_VanillaUI",
        "domain": "Éducation & Quiz Interactif",
        "instructions": (
            "Generate realistic developer prompts asking for interactive multiple-choice quiz apps, QCM trivia, "
            "and flashcard evaluation platforms with live scores and explanations in EN and FR."
        )
    },
    {
        "archetype": "DATASET_ANALYZER",
        "architecture": "FastAPI_DatasetEngine_VanillaUI",
        "domain": "Data Science & Analyse de Données",
        "instructions": (
            "Generate realistic developer prompts asking for dataset analysis tools: "
            "counting total lines in a dataset or CSV, row counters, calculating lines and words, "
            "dataset inspection, column statistics, data cleaner, tabular preview with metrics. "
            "Include prompts like 'make a website for calculating total of lines in a dataset', "
            "'outil pour compter les lignes d'un fichier CSV', 'dataset row counter tool', in FR and EN."
        )
    },
    {
        "archetype": "ALGO_COMPUTE",
        "architecture": "Python_Algorithmic_Module",
        "domain": "Algorithmes & Calcul Haute Performance",
        "instructions": (
            "Generate realistic developer prompts asking for pure Python algorithms: "
            "quicksort, mergesort, Dijkstra shortest path, sieve of Eratosthenes, 0/1 knapsack, "
            "binary search, Fibonacci dynamic programming, cycle detection in graphs, Levenshtein distance, "
            "AVL trees, LRU cache. In English and French."
        )
    },
    {
        "archetype": "SQL_RELATIONAL",
        "architecture": "SQLite_3NF_Relational_Schema",
        "domain": "Bases de Données Relationnelles & SQL",
        "instructions": (
            "Generate realistic developer prompts asking for SQLite 3NF normalized relational database schemas "
            "and interactive SQL query tools: clinic/hospital database, university student grades schema, "
            "library book loans, e-commerce orders, car rental, flight reservations, with foreign keys and SQL queries. "
            "In French and English."
        )
    },
    {
        "archetype": "REST_API_CRUD",
        "architecture": "FastAPI_Pydantic_SQLite",
        "domain": "Ingénierie Logicielle & Services Web",
        "instructions": (
            "Generate realistic developer prompts asking for FastAPI REST CRUD services: "
            "student management API, veterinary clinic pets API, hotel room booking API, inventory management API, "
            "human resources employees API, real estate property API. In French and English."
        )
    },
    {
        "archetype": "WEB_SHOWCASE",
        "architecture": "FastAPI_HTML5_VanillaCSS",
        "domain": "Web & Communication Digitale",
        "instructions": (
            "Generate realistic developer prompts asking for showcase websites and landing pages: "
            "digital agency showcase with hero section, gastronomic restaurant website with interactive menu, "
            "architecture firm portfolio, personal software engineer portfolio with contact form. In French and English."
        )
    }
]


def call_gemini_batch(api_key: str, cfg: Dict[str, Any], count: int = 6) -> List[Dict[str, Any]]:
    """Appelle Gemini pour générer un lot ciblé (5-6 exemples) pour une latence rapide."""
    target_arch = cfg["archetype"]
    arch_pattern = cfg["architecture"]
    domain = cfg["domain"]
    instructions = cfg["instructions"]

    system_prompt = (
        f"You are a master software engineering dataset curator. "
        f"Generate exactly {count} distinct, realistic developer prompts for archetype '{target_arch}'.\n"
        f"Context details: {instructions}\n"
        f"Mix English and French prompts. Include casual, short ('make a calculatrice', 'todo app', 'sqlite clinic'), and detailed prompts.\n"
        f"Return STRICTLY a JSON array of objects:\n"
        f'[{{"prompt": "...", "task_type": "{target_arch}", "architecture_pattern": "{arch_pattern}", "domain": "{domain}", "security_tier": "standard_owasp"}}]'
    )

    payload = {
        "contents": [{"parts": [{"text": system_prompt}]}],
        "generationConfig": {
            "temperature": 0.85,
            "maxOutputTokens": 4000,
            "responseMimeType": "application/json"
        }
    }

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash:generateContent?key={api_key}"
    for attempt in range(3):
        try:
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST"
            )
            with urllib.request.urlopen(req, timeout=45) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                text_part = data["candidates"][0]["content"]["parts"][0]["text"].strip()
                parsed = _parse_json_from_llm(text_part)
                if isinstance(parsed, list):
                    cleaned = []
                    for item in parsed:
                        p = item.get("prompt", "").strip()
                        if p:
                            cleaned.append({
                                "prompt": p,
                                "task_type": target_arch,
                                "architecture_pattern": arch_pattern,
                                "domain": item.get("domain", domain),
                                "security_tier": item.get("security_tier", "standard_owasp"),
                                "source": "gemini-3.5-flash"
                            })
                    return cleaned
        except urllib.error.HTTPError as e:
            if e.code == 429:
                logger.info(f"  [~] Quota/Rate limit (429) atteint pour {target_arch}. Pause de 12s (tentative {attempt+1}/3)...")
                time.sleep(12)
                continue
            logger.warning(f"  [-] Erreur HTTP {e.code} pour {target_arch}: {e}")
            break
        except Exception as e:
            logger.warning(f"  [-] Échec de génération Gemini pour {target_arch}: {e}")
            break
    return []


# Corpus combinatoire étendu garantissant la couverture absolue de chaque cas limite
COMBINATORIAL_CASES: List[Dict[str, Any]] = [
    # --- INTERACTIVE_CALCULATOR ---
    {"prompt": "make a calculatrice", "task_type": "INTERACTIVE_CALCULATOR", "architecture_pattern": "FastAPI_MathEngine_VanillaUI", "domain": "Calcul & Moteur Mathématique"},
    {"prompt": "make a calculator", "task_type": "INTERACTIVE_CALCULATOR", "architecture_pattern": "FastAPI_MathEngine_VanillaUI", "domain": "Calcul & Moteur Mathématique"},
    {"prompt": "faire une calculatrice", "task_type": "INTERACTIVE_CALCULATOR", "architecture_pattern": "FastAPI_MathEngine_VanillaUI", "domain": "Calcul & Moteur Mathématique"},
    {"prompt": "faire une calculette", "task_type": "INTERACTIVE_CALCULATOR", "architecture_pattern": "FastAPI_MathEngine_VanillaUI", "domain": "Calcul & Moteur Mathématique"},
    {"prompt": "créer une calculatrice en ligne", "task_type": "INTERACTIVE_CALCULATOR", "architecture_pattern": "FastAPI_MathEngine_VanillaUI", "domain": "Calcul & Moteur Mathématique"},
    {"prompt": "calculatrice en ligne", "task_type": "INTERACTIVE_CALCULATOR", "architecture_pattern": "FastAPI_MathEngine_VanillaUI", "domain": "Calcul & Moteur Mathématique"},
    {"prompt": "calculette interactive", "task_type": "INTERACTIVE_CALCULATOR", "architecture_pattern": "FastAPI_MathEngine_VanillaUI", "domain": "Calcul & Moteur Mathématique"},
    {"prompt": "online calculator web app", "task_type": "INTERACTIVE_CALCULATOR", "architecture_pattern": "FastAPI_MathEngine_VanillaUI", "domain": "Calcul & Moteur Mathématique"},
    {"prompt": "build a digital arithmetic calculator", "task_type": "INTERACTIVE_CALCULATOR", "architecture_pattern": "FastAPI_MathEngine_VanillaUI", "domain": "Calcul & Moteur Mathématique"},
    {"prompt": "créer un outil de calcul arithmétique", "task_type": "INTERACTIVE_CALCULATOR", "architecture_pattern": "FastAPI_MathEngine_VanillaUI", "domain": "Calcul & Moteur Mathématique"},
    {"prompt": "calculatrice avec pavé tactile et historique", "task_type": "INTERACTIVE_CALCULATOR", "architecture_pattern": "FastAPI_MathEngine_VanillaUI", "domain": "Calcul & Moteur Mathématique"},
    {"prompt": "scientific calculator web application", "task_type": "INTERACTIVE_CALCULATOR", "architecture_pattern": "FastAPI_MathEngine_VanillaUI", "domain": "Calcul & Moteur Mathématique"},
    {"prompt": "mortgage and loan payment calculator", "task_type": "INTERACTIVE_CALCULATOR", "architecture_pattern": "FastAPI_MathEngine_VanillaUI", "domain": "Calcul & Moteur Mathématique"},
    {"prompt": "calculateur de mensualité de prêt immobilier", "task_type": "INTERACTIVE_CALCULATOR", "architecture_pattern": "FastAPI_MathEngine_VanillaUI", "domain": "Calcul & Moteur Mathématique"},
    {"prompt": "currency and unit conversion calculator", "task_type": "INTERACTIVE_CALCULATOR", "architecture_pattern": "FastAPI_MathEngine_VanillaUI", "domain": "Calcul & Moteur Mathématique"},
    {"prompt": "tip calculator with bill split", "task_type": "INTERACTIVE_CALCULATOR", "architecture_pattern": "FastAPI_MathEngine_VanillaUI", "domain": "Calcul & Moteur Mathématique"},
    {"prompt": "calculateur de pourboire et partage d'addition", "task_type": "INTERACTIVE_CALCULATOR", "architecture_pattern": "FastAPI_MathEngine_VanillaUI", "domain": "Calcul & Moteur Mathématique"},
    {"prompt": "BMI and calorie deficit calculator", "task_type": "INTERACTIVE_CALCULATOR", "architecture_pattern": "FastAPI_MathEngine_VanillaUI", "domain": "Calcul & Moteur Mathématique"},
    {"prompt": "calculateur IMC et métabolisme basal", "task_type": "INTERACTIVE_CALCULATOR", "architecture_pattern": "FastAPI_MathEngine_VanillaUI", "domain": "Calcul & Moteur Mathématique"},
    {"prompt": "web calculator to evaluate math expressions safely", "task_type": "INTERACTIVE_CALCULATOR", "architecture_pattern": "FastAPI_MathEngine_VanillaUI", "domain": "Calcul & Moteur Mathématique"},
    {"prompt": "application de calculatrice simple et rapide", "task_type": "INTERACTIVE_CALCULATOR", "architecture_pattern": "FastAPI_MathEngine_VanillaUI", "domain": "Calcul & Moteur Mathématique"},
    {"prompt": "créer un widget de calculatrice responsive", "task_type": "INTERACTIVE_CALCULATOR", "architecture_pattern": "FastAPI_MathEngine_VanillaUI", "domain": "Calcul & Moteur Mathématique"},

    # --- INTERACTIVE_TODO ---
    {"prompt": "make a todo app", "task_type": "INTERACTIVE_TODO", "architecture_pattern": "FastAPI_Pydantic_VanillaUI", "domain": "Productivité & Gestion de Tâches"},
    {"prompt": "make a todo list", "task_type": "INTERACTIVE_TODO", "architecture_pattern": "FastAPI_Pydantic_VanillaUI", "domain": "Productivité & Gestion de Tâches"},
    {"prompt": "créer une application todo list", "task_type": "INTERACTIVE_TODO", "architecture_pattern": "FastAPI_Pydantic_VanillaUI", "domain": "Productivité & Gestion de Tâches"},
    {"prompt": "gestionnaire de tâches interactif", "task_type": "INTERACTIVE_TODO", "architecture_pattern": "FastAPI_Pydantic_VanillaUI", "domain": "Productivité & Gestion de Tâches"},
    {"prompt": "build a task manager with priorities and filter status", "task_type": "INTERACTIVE_TODO", "architecture_pattern": "FastAPI_Pydantic_VanillaUI", "domain": "Productivité & Gestion de Tâches"},
    {"prompt": "créer une checklist kanban pour organiser ses tâches", "task_type": "INTERACTIVE_TODO", "architecture_pattern": "FastAPI_Pydantic_VanillaUI", "domain": "Productivité & Gestion de Tâches"},
    {"prompt": "todo list with add toggle delete and filter", "task_type": "INTERACTIVE_TODO", "architecture_pattern": "FastAPI_Pydantic_VanillaUI", "domain": "Productivité & Gestion de Tâches"},
    {"prompt": "application de suivi des tâches quotidiennes", "task_type": "INTERACTIVE_TODO", "architecture_pattern": "FastAPI_Pydantic_VanillaUI", "domain": "Productivité & Gestion de Tâches"},
    {"prompt": "sprint task board with backlog and completed tasks", "task_type": "INTERACTIVE_TODO", "architecture_pattern": "FastAPI_Pydantic_VanillaUI", "domain": "Productivité & Gestion de Tâches"},
    {"prompt": "tableau kanban interactif pour équipe", "task_type": "INTERACTIVE_TODO", "architecture_pattern": "FastAPI_Pydantic_VanillaUI", "domain": "Productivité & Gestion de Tâches"},
    {"prompt": "liste de tâches personnelles avec dates d'échéance", "task_type": "INTERACTIVE_TODO", "architecture_pattern": "FastAPI_Pydantic_VanillaUI", "domain": "Productivité & Gestion de Tâches"},

    # --- PHOTO_CAROUSEL ---
    {"prompt": "make a photo carousel", "task_type": "PHOTO_CAROUSEL", "architecture_pattern": "FastAPI_MediaGallery_VanillaUI", "domain": "Photographie & Médias Numériques"},
    {"prompt": "make a website for video carrousel", "task_type": "PHOTO_CAROUSEL", "architecture_pattern": "FastAPI_MediaGallery_VanillaUI", "domain": "Photographie & Médias Numériques"},
    {"prompt": "galerie photo interactive en carrousel avec miniatures et lecture auto", "task_type": "PHOTO_CAROUSEL", "architecture_pattern": "FastAPI_MediaGallery_VanillaUI", "domain": "Photographie & Médias Numériques"},
    {"prompt": "carrousel vidéo interactif avec lecteur MP4 et formulaire d'ajout", "task_type": "PHOTO_CAROUSEL", "architecture_pattern": "FastAPI_MediaGallery_VanillaUI", "domain": "Photographie & Médias Numériques"},

    # --- WEATHER_DASHBOARD ---
    {"prompt": "interactive weather dashboard with 5-day forecast", "task_type": "WEATHER_DASHBOARD", "architecture_pattern": "FastAPI_Weather_VanillaUI", "domain": "Météorologie & Climat"},
    {"prompt": "tableau de bord météo avec recherche de ville et prévisions climatiques", "task_type": "WEATHER_DASHBOARD", "architecture_pattern": "FastAPI_Weather_VanillaUI", "domain": "Météorologie & Climat"},

    # --- COUNTDOWN_POMODORO ---
    {"prompt": "pomodoro focus timer with break cycles", "task_type": "COUNTDOWN_POMODORO", "architecture_pattern": "FastAPI_Pomodoro_VanillaUI", "domain": "Productivité & Gestion du Temps"},
    {"prompt": "minuteur pomodoro interactif avec sessions de concentration et pauses", "task_type": "COUNTDOWN_POMODORO", "architecture_pattern": "FastAPI_Pomodoro_VanillaUI", "domain": "Productivité & Gestion du Temps"},

    # --- ECOMMERCE_CATALOG ---
    {"prompt": "e-commerce product catalog with interactive shopping cart", "task_type": "ECOMMERCE_CATALOG", "architecture_pattern": "FastAPI_ShopCart_VanillaUI", "domain": "Commerce & Vente en Ligne"},
    {"prompt": "boutique en ligne avec catalogue produits et tiroir panier interactif", "task_type": "ECOMMERCE_CATALOG", "architecture_pattern": "FastAPI_ShopCart_VanillaUI", "domain": "Commerce & Vente en Ligne"},

    # --- QUIZ_APP ---
    {"prompt": "interactive quiz app with score and timer", "task_type": "QUIZ_APP", "architecture_pattern": "FastAPI_Quiz_VanillaUI", "domain": "Éducation & Quiz Interactif"},
    {"prompt": "application qcm en ligne avec explications et score final", "task_type": "QUIZ_APP", "architecture_pattern": "FastAPI_Quiz_VanillaUI", "domain": "Éducation & Quiz Interactif"},

    # --- DATASET_ANALYZER ---
    {"prompt": "make a website for calculating total of lines in a dataset", "task_type": "DATASET_ANALYZER", "architecture_pattern": "FastAPI_DatasetEngine_VanillaUI", "domain": "Data Science & Analyse de Données"},
    {"prompt": "make a website for calculating total of lignes in a dataset", "task_type": "DATASET_ANALYZER", "architecture_pattern": "FastAPI_DatasetEngine_VanillaUI", "domain": "Data Science & Analyse de Données"},
    {"prompt": "build an application to upload a dataset and count total rows", "task_type": "DATASET_ANALYZER", "architecture_pattern": "FastAPI_DatasetEngine_VanillaUI", "domain": "Data Science & Analyse de Données"},
    {"prompt": "create a CSV dataset line counter and data quality checker", "task_type": "DATASET_ANALYZER", "architecture_pattern": "FastAPI_DatasetEngine_VanillaUI", "domain": "Data Science & Analyse de Données"},
    {"prompt": "développer une application web pour importer un dataset et calculer le nombre de lignes", "task_type": "DATASET_ANALYZER", "architecture_pattern": "FastAPI_DatasetEngine_VanillaUI", "domain": "Data Science & Analyse de Données"},
    {"prompt": "outil web pour analyser un jeu de données tabulaire avec métriques", "task_type": "DATASET_ANALYZER", "architecture_pattern": "FastAPI_DatasetEngine_VanillaUI", "domain": "Data Science & Analyse de Données"},
    {"prompt": "compteur de lignes de dataset csv avec aperçu tabulaire", "task_type": "DATASET_ANALYZER", "architecture_pattern": "FastAPI_DatasetEngine_VanillaUI", "domain": "Data Science & Analyse de Données"},
    {"prompt": "tool to count lines words and columns in dataset or text files", "task_type": "DATASET_ANALYZER", "architecture_pattern": "FastAPI_DatasetEngine_VanillaUI", "domain": "Data Science & Analyse de Données"},
    {"prompt": "dataset row counter and summary statistics calculator", "task_type": "DATASET_ANALYZER", "architecture_pattern": "FastAPI_DatasetEngine_VanillaUI", "domain": "Data Science & Analyse de Données"},
    {"prompt": "analyser un fichier CSV calculer le total de lignes et filtrer les valeurs nulles", "task_type": "DATASET_ANALYZER", "architecture_pattern": "FastAPI_DatasetEngine_VanillaUI", "domain": "Data Science & Analyse de Données"},
    {"prompt": "CSV inspector showing total records empty lines and column data types", "task_type": "DATASET_ANALYZER", "architecture_pattern": "FastAPI_DatasetEngine_VanillaUI", "domain": "Data Science & Analyse de Données"},

    # --- ALGO_COMPUTE ---
    {"prompt": "create a python algorithm to sort a list using quicksort with pivot selection", "task_type": "ALGO_COMPUTE", "architecture_pattern": "Python_Algorithmic_Module", "domain": "Algorithmes & Calcul Haute Performance"},
    {"prompt": "implémenter l'algorithme de tri à bulles (bubble sort) en Python avec comptage d'opérations", "task_type": "ALGO_COMPUTE", "architecture_pattern": "Python_Algorithmic_Module", "domain": "Algorithmes & Calcul Haute Performance"},
    {"prompt": "write a python program to calculate prime numbers up to N using sieve of Eratosthenes", "task_type": "ALGO_COMPUTE", "architecture_pattern": "Python_Algorithmic_Module", "domain": "Algorithmes & Calcul Haute Performance"},
    {"prompt": "développer un module de tri fusion (merge sort) avec mesure du temps d'exécution en ms", "task_type": "ALGO_COMPUTE", "architecture_pattern": "Python_Algorithmic_Module", "domain": "Algorithmes & Calcul Haute Performance"},
    {"prompt": "calculer la suite de Fibonacci jusqu'au terme N par programmation dynamique mémoïsée", "task_type": "ALGO_COMPUTE", "architecture_pattern": "Python_Algorithmic_Module", "domain": "Algorithmes & Calcul Haute Performance"},
    {"prompt": "implement binary search algorithm in python for sorted integer arrays", "task_type": "ALGO_COMPUTE", "architecture_pattern": "Python_Algorithmic_Module", "domain": "Algorithmes & Calcul Haute Performance"},
    {"prompt": "algorithme de recherche du plus court chemin de Dijkstra avec tas binaire", "task_type": "ALGO_COMPUTE", "architecture_pattern": "Python_Algorithmic_Module", "domain": "Algorithmes & Calcul Haute Performance"},
    {"prompt": "résoudre le problème du sac à dos 0/1 par programmation dynamique", "task_type": "ALGO_COMPUTE", "architecture_pattern": "Python_Algorithmic_Module", "domain": "Algorithmes & Calcul Haute Performance"},
    {"prompt": "create an algorithm to detect cycles in a directed graph using DFS", "task_type": "ALGO_COMPUTE", "architecture_pattern": "Python_Algorithmic_Module", "domain": "Algorithmes & Calcul Haute Performance"},
    {"prompt": "calculer la distance d'édition de Levenshtein entre deux chaînes de caractères", "task_type": "ALGO_COMPUTE", "architecture_pattern": "Python_Algorithmic_Module", "domain": "Algorithmes & Calcul Haute Performance"},
    {"prompt": "implémenter un arbre binaire de recherche AVL avec rotations d'équilibrage", "task_type": "ALGO_COMPUTE", "architecture_pattern": "Python_Algorithmic_Module", "domain": "Algorithmes & Calcul Haute Performance"},
    {"prompt": "conception d'un cache LRU en Python avec temps d'accès O(1)", "task_type": "ALGO_COMPUTE", "architecture_pattern": "Python_Algorithmic_Module", "domain": "Algorithmes & Calcul Haute Performance"},

    # --- SQL_RELATIONAL ---
    {"prompt": "make a tool to query sqlite database and show tables with 3NF relational schema", "task_type": "SQL_RELATIONAL", "architecture_pattern": "SQLite_3NF_Relational_Schema", "domain": "Bases de Données Relationnelles & SQL"},
    {"prompt": "créer une console interactive pour exécuter des requêtes SQL SELECT sur SQLite", "task_type": "SQL_RELATIONAL", "architecture_pattern": "SQLite_3NF_Relational_Schema", "domain": "Bases de Données Relationnelles & SQL"},
    {"prompt": "build an SQLite relational database query tool with foreign keys and schema explorer", "task_type": "SQL_RELATIONAL", "architecture_pattern": "SQLite_3NF_Relational_Schema", "domain": "Bases de Données Relationnelles & SQL"},
    {"prompt": "développer une interface pour interroger une base relationnelle SQLite normalisée 3NF", "task_type": "SQL_RELATIONAL", "architecture_pattern": "SQLite_3NF_Relational_Schema", "domain": "Bases de Données Relationnelles & SQL"},
    {"prompt": "créer un schéma SQL avec tables etudiant, cours et notes reliées par clés étrangères", "task_type": "SQL_RELATIONAL", "architecture_pattern": "SQLite_3NF_Relational_Schema", "domain": "Bases de Données Relationnelles & SQL"},
    {"prompt": "modéliser une base relationnelle SQLite pour bibliothèque avec livres et emprunts en 3NF", "task_type": "SQL_RELATIONAL", "architecture_pattern": "SQLite_3NF_Relational_Schema", "domain": "Bases de Données Relationnelles & SQL"},
    {"prompt": "concevoir la base de données d'un hôpital avec patients, consultations et médecins en 3NF", "task_type": "SQL_RELATIONAL", "architecture_pattern": "SQLite_3NF_Relational_Schema", "domain": "Bases de Données Relationnelles & SQL"},
    {"prompt": "SQL query studio to inspect tables, run joins and export query records", "task_type": "SQL_RELATIONAL", "architecture_pattern": "SQLite_3NF_Relational_Schema", "domain": "Bases de Données Relationnelles & SQL"},
    {"prompt": "schéma relationnel SQLite pour e-commerce avec commandes clients et articles", "task_type": "SQL_RELATIONAL", "architecture_pattern": "SQLite_3NF_Relational_Schema", "domain": "Bases de Données Relationnelles & SQL"},
    {"prompt": "relational database design for hotel room reservations with check-in and check-out dates", "task_type": "SQL_RELATIONAL", "architecture_pattern": "SQLite_3NF_Relational_Schema", "domain": "Bases de Données Relationnelles & SQL"},

    # --- REST_API_CRUD ---
    {"prompt": "créer une API REST FastAPI de gestion des étudiants avec notes et filières", "task_type": "REST_API_CRUD", "architecture_pattern": "FastAPI_Pydantic_SQLite", "domain": "Système d'Information Universitaire"},
    {"prompt": "build a REST API for university students with gpa calculation and courses", "task_type": "REST_API_CRUD", "architecture_pattern": "FastAPI_Pydantic_SQLite", "domain": "Système d'Information Universitaire"},
    {"prompt": "créer une API de gestion de stock e-commerce avec produits et seuils d'alerte", "task_type": "REST_API_CRUD", "architecture_pattern": "FastAPI_Pydantic_SQLite", "domain": "Commerce & Gestion de Stocks"},
    {"prompt": "build an inventory management system with products and suppliers", "task_type": "REST_API_CRUD", "architecture_pattern": "FastAPI_Pydantic_SQLite", "domain": "Commerce & Gestion de Stocks"},
    {"prompt": "créer une API de bibliothèque avec gestion des livres, adhérents et emprunts", "task_type": "REST_API_CRUD", "architecture_pattern": "FastAPI_Pydantic_SQLite", "domain": "Culture & Gestion de Bibliothèque"},
    {"prompt": "build a REST API for veterinary clinic with animals, appointments and vaccines", "task_type": "REST_API_CRUD", "architecture_pattern": "FastAPI_Pydantic_SQLite", "domain": "Santé & Soins Médicaux"},
    {"prompt": "créer une API de réservation de chambres d'hôtel avec dates et disponibilités", "task_type": "REST_API_CRUD", "architecture_pattern": "FastAPI_Pydantic_SQLite", "domain": "Hôtellerie & Tourisme"},
    {"prompt": "FastAPI backend for real estate properties with price and city filters", "task_type": "REST_API_CRUD", "architecture_pattern": "FastAPI_Pydantic_SQLite", "domain": "Immobilier & Gestion Locative"},
    {"prompt": "système backend de gestion de parc automobile avec alertes de maintenance", "task_type": "REST_API_CRUD", "architecture_pattern": "FastAPI_Pydantic_SQLite", "domain": "Transport & Gestion de Flotte"},
    {"prompt": "API de recrutement RH pour candidatures, entretiens et scoring des profils", "task_type": "REST_API_CRUD", "architecture_pattern": "FastAPI_Pydantic_SQLite", "domain": "Ressources Humaines & Recrutement"},
    {"prompt": "daily habit tracker with streak counters and progress bars", "task_type": "REST_API_CRUD", "architecture_pattern": "FastAPI_Pydantic_SQLite", "domain": "Santé, Sport & Habitudes"},

    # --- WEB_SHOWCASE ---
    {"prompt": "créer un site web vitrine moderne avec section hero pour une agence digitale", "task_type": "WEB_SHOWCASE", "architecture_pattern": "FastAPI_HTML5_VanillaCSS", "domain": "Web & Communication Digitale"},
    {"prompt": "build an interactive showcase website for a tech startup with team and contact form", "task_type": "WEB_SHOWCASE", "architecture_pattern": "FastAPI_HTML5_VanillaCSS", "domain": "Web & Communication Digitale"},
    {"prompt": "site internet élégant pour restaurant gastronomique avec menu et réservation", "task_type": "WEB_SHOWCASE", "architecture_pattern": "FastAPI_HTML5_VanillaCSS", "domain": "Restauration & Gastronomie"},
    {"prompt": "portfolio interactif pour architecte avec galerie de projets et formulaire", "task_type": "WEB_SHOWCASE", "architecture_pattern": "FastAPI_HTML5_VanillaCSS", "domain": "Web & Communication Digitale"},
    {"prompt": "showcase landing page for a mobile application with download CTA", "task_type": "WEB_SHOWCASE", "architecture_pattern": "FastAPI_HTML5_VanillaCSS", "domain": "Web & Communication Digitale"},
    {"prompt": "site vitrine pour cabinet dentaire avec équipe médicale et horaires d'ouverture", "task_type": "WEB_SHOWCASE", "architecture_pattern": "FastAPI_HTML5_VanillaCSS", "domain": "Santé & Soins Médicaux"},
]


def generate_full_gemini_dataset(offline_only: bool = False) -> List[Dict[str, Any]]:
    """Génère un corpus complet via Gemini et le fusionne avec le socle combinatoire."""
    from scripts.generate_offline_dataset import infer_capabilities_and_security

    api_key = "" if offline_only else load_gemini_api_key()
    all_samples: List[Dict[str, Any]] = []

    # 1. Charger d'abord les exemples existants si le fichier existe (et normaliser les conflits habit tracker)
    if OUTPUT_FILE.exists():
        try:
            existing = json.loads(OUTPUT_FILE.read_text(encoding="utf-8"))
            if isinstance(existing, list):
                for s in existing:
                    p_low = s.get("prompt", "").lower()
                    if ("habit tracker" in p_low or "tracker d'habitudes" in p_low) and "task manager" not in p_low:
                        s["task_type"] = "REST_API_CRUD"
                        s["architecture_pattern"] = "FastAPI_Pydantic_SQLite"
                        s["domain"] = "Santé, Sport & Habitudes"
                    if "capabilities" not in s or "security_tier" not in s:
                        caps, sec = infer_capabilities_and_security(s.get("prompt", ""), s.get("task_type", "REST_API_CRUD"))
                        s.setdefault("capabilities", caps)
                        s.setdefault("security_tier", sec)
                    all_samples.append(s)
                logger.info(f"Fichier existant chargé : {len(existing)} exemples.")
        except Exception:
            pass

    # 2. Intégrer tout le corpus combinatoire de base
    seen_prompts = {s["prompt"].lower().strip() for s in all_samples}
    added_base = 0
    for item in COMBINATORIAL_CASES:
        p_clean = item["prompt"].lower().strip()
        if p_clean not in seen_prompts:
            item_copy = dict(item)
            item_copy["source"] = "combinatorial_benchmark"
            caps, sec = infer_capabilities_and_security(item_copy["prompt"], item_copy["task_type"])
            item_copy.setdefault("capabilities", caps)
            item_copy.setdefault("security_tier", sec)
            all_samples.append(item_copy)
            seen_prompts.add(p_clean)
            added_base += 1
    logger.info(f"{added_base} cas de référence combinatoires ajoutés.")

    # 3. Interroger Google Gemini API pour chaque archétype
    if api_key:
        logger.info("[*] Appel de Google Gemini 3.5 Flash pour générer des cas réels supplémentaires...")
        for cfg in ARCHETYPE_CONFIGS:
            arch = cfg["archetype"]
            # 2 petits lots de 5 par archétype pour rapidité et fiabilité
            for b in range(2):
                try:
                    logger.info(f"  -> Génération Gemini pour {arch} (lot {b+1}/2)...")
                    batch = call_gemini_batch(api_key, cfg, count=5)
                    new_count = 0
                    for item in batch:
                        p_clean = item["prompt"].lower().strip()
                        if p_clean not in seen_prompts:
                            caps, sec = infer_capabilities_and_security(item["prompt"], item["task_type"])
                            item.setdefault("capabilities", caps)
                            item.setdefault("security_tier", sec)
                            all_samples.append(item)
                            seen_prompts.add(p_clean)
                            new_count += 1
                    logger.info(f"     [+] {new_count} nouveaux cas Gemini ajoutés pour {arch}")
                    time.sleep(3.5)
                except Exception as e:
                    logger.warning(f"Erreur batch Gemini: {e}")

    # Sauvegarder dans data/sample/gemini_generated_cases.json
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(json.dumps(all_samples, indent=2, ensure_ascii=False), encoding="utf-8")
    logger.info(f"\n[✓] Succès : {len(all_samples)} cas d'entraînement uniques sauvegardés dans {OUTPUT_FILE}")
    return all_samples


if __name__ == "__main__":
    offline = "--offline-sync" in sys.argv
    generate_full_gemini_dataset(offline_only=offline)
