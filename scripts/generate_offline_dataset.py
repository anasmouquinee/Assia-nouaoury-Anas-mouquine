"""Générateur linguistique hors-ligne diversifié et équilibré (100% autonome).

Produit un corpus d'entraînement structuré couvrant les 12 archétypes logiciels,
~30 domaines métier fins, des capacités composables multi-labels et la sécurité OWASP bilingue,
avec regroupement explicite par racine (`core_group`) pour une validation croisée sans fuite.
"""
from __future__ import annotations

import json
import logging
import re
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_FILE = BASE_DIR / "data" / "sample" / "comprehensive_offline_cases.json"
HOLDOUT_FILE = BASE_DIR / "data" / "eval" / "holdout_prompts.json"

ARCH_MAPPING: Dict[str, str] = {
    "ALGO_COMPUTE": "Python_Algorithmic_Module",
    "SQL_RELATIONAL": "SQLite_3NF_Relational_Schema",
    "DATASET_ANALYZER": "FastAPI_DatasetEngine_VanillaUI",
    "INTERACTIVE_CALCULATOR": "FastAPI_MathEngine_VanillaUI",
    "INTERACTIVE_TODO": "FastAPI_Pydantic_VanillaUI",
    "PHOTO_CAROUSEL": "FastAPI_MediaGallery_VanillaUI",
    "WEATHER_DASHBOARD": "FastAPI_Weather_VanillaUI",
    "COUNTDOWN_POMODORO": "FastAPI_Pomodoro_VanillaUI",
    "ECOMMERCE_CATALOG": "FastAPI_ShopCart_VanillaUI",
    "QUIZ_APP": "FastAPI_Quiz_VanillaUI",
    "WEB_SHOWCASE": "FastAPI_HTML5_VanillaCSS",
    "REST_API_CRUD": "FastAPI_Pydantic_SQLite",
}


def _norm(text: str) -> str:
    clean = unicodedata.normalize("NFKD", text).encode("ASCII", "ignore").decode("utf-8").lower()
    return re.sub(r"\s+", " ", clean).strip()


def infer_capabilities_and_security(
    prompt: str,
    task_type: str,
    explicit_caps: List[str] | None = None,
) -> Tuple[List[str], str]:
    """Déduit les drapeaux de capacités multi-labels et le niveau de sécurité OWASP bilingue."""
    n = _norm(prompt)
    caps: Set[str] = set(explicit_caps or [])

    if task_type == "INTERACTIVE_CALCULATOR":
        if any(k in n for k in ["pret", "emprunt", "mortgage", "loan", "amortiss", "mensualit", "credit", "interet"]):
            caps.add("has_loan_amortization")
        if any(k in n for k in ["imc", "bmi", "calori", "metabolis", "poids", "body mass"]):
            caps.add("has_bmi_metrics")
        if any(k in n for k in ["convert", "devis", "currency", "argent", "monnaie", "euro", "dollar", "dirham", "unite", "unit", "pourboire", "tip", "tva", "remise", "discount", "metric"]):
            caps.add("has_unit_converter")

    if task_type == "PHOTO_CAROUSEL":
        if any(k in n for k in ["video", "mp4", "stream", "clip", "film", "lecteur video"]):
            caps.add("has_video_media")

    if task_type in ("REST_API_CRUD", "SQL_RELATIONAL") or any(k in n for k in ["sqlite", "base de donnees", "database", "3nf", "3fn", "sql"]):
        if task_type in ("REST_API_CRUD", "SQL_RELATIONAL"):
            caps.add("has_sqlite_persistence")

    if any(k in n for k in ["kanban", "colonne", "column", "backlog", "sprint board", "drag", "deplacer"]):
        if task_type == "INTERACTIVE_TODO":
            caps.add("has_kanban_board")

    if any(k in n for k in ["graphiq", "chart", "courbe", "histogram", "statistiq", "metrics", "analytics", "visualis"]):
        caps.add("has_charts")

    if any(k in n for k in ["filtr", "filter", "recherch", "search", "paginat", "categ", "sort by", "trier par"]):
        if task_type in ("REST_API_CRUD", "INTERACTIVE_TODO", "ECOMMERCE_CATALOG", "WEATHER_DASHBOARD", "WEB_SHOWCASE"):
            caps.add("has_search_filter")

    if task_type == "WEB_SHOWCASE" or any(k in n for k in ["contact", "devis", "newsletter", "formulaire", "inquiry"]):
        if task_type == "WEB_SHOWCASE":
            caps.add("has_contact_form")

    sec_keywords = [
        "jwt", "oauth", "rbac", "mot de passe", "mots de passe", "password",
        "authentifi", "chiffrement", "encrypt", "cle api", "api key", "token",
        "securise", "owasp", "coffre", "vault", "bancaire", "banking", "audit securite",
        "role-based", "controle d'acces", "access control",
    ]
    is_high_sec = any(k in n for k in sec_keywords)
    if is_high_sec:
        caps.add("has_auth_security")

    sec_tier = "high_security_owasp" if is_high_sec else "standard_owasp"
    return sorted(caps), sec_tier


# Chaque entrée : (group_id, domain, fr_variants, en_variants, explicit_caps)
STEM_BANK: Dict[str, List[Tuple[str, str, List[str], List[str], List[str]]]] = {
    "ALGO_COMPUTE": [
        (
            "quicksort",
            "Algorithmes & Calcul Haute Performance",
            [
                "Implémenter l'algorithme de tri rapide Quicksort en Python avec sélection du pivot",
                "Écrire un module Python de tri rapide récursif avec comptage des comparaisons",
                "Coder Quicksort en Python et mesurer son temps d'exécution en millisecondes",
                "tri rapide python",
            ],
            [
                "Implement the quicksort sorting algorithm in Python with pivot partitioning",
                "Write a Python quicksort benchmark tracking comparisons and swaps",
                "Develop a recursive quick sort module in Python with runtime metrics",
                "quicksort python",
            ],
            [],
        ),
        (
            "mergesort_bubblesort",
            "Algorithmes & Calcul Haute Performance",
            [
                "Développer les algorithmes de tri fusion et tri à bulles en Python avec comparatif",
                "Implémenter le tri à bulles (bubble sort) et merge sort avec analyse de complexité",
                "Créer un banc d'essai pour comparer merge sort et bubble sort en Python",
            ],
            [
                "Implement merge sort and bubble sort algorithms in Python with operation counts",
                "Write a stable merge sort function in Python with latency measurement",
                "Code bubble sort in Python with early stopping and swap counter",
            ],
            [],
        ),
        (
            "dijkstra",
            "Algorithmes & Calcul Haute Performance",
            [
                "Implémenter l'algorithme de Dijkstra en Python pour le plus court chemin dans un graphe pondéré",
                "Écrire un solveur Python utilisant Dijkstra et une file de priorité heapq",
                "Développer la recherche du chemin minimal de Dijkstra sur graphe orienté",
            ],
            [
                "Implement Dijkstra shortest path algorithm in Python using a min-heap priority queue",
                "Write a Python weighted graph shortest path solver with path reconstruction",
                "Code Dijkstra graph traversal algorithm in pure Python",
            ],
            [],
        ),
        (
            "primes_sieve",
            "Algorithmes & Calcul Haute Performance",
            [
                "Écrire un programme Python pour générer les nombres premiers avec le crible d'Ératosthène",
                "Implémenter le crible d'Ératosthène jusqu'à N en Python optimisé",
                "Calculer la liste des nombres premiers inférieurs à N par algorithme du crible",
            ],
            [
                "Write a Python program to calculate prime numbers up to N using sieve of Eratosthenes",
                "Implement the Sieve of Eratosthenes algorithm in Python for fast prime generation",
                "Code a prime numbers generator using segmented sieve in Python",
            ],
            [],
        ),
        (
            "fibonacci_knapsack",
            "Algorithmes & Calcul Haute Performance",
            [
                "Résoudre le problème du sac à dos 0/1 par programmation dynamique en Python",
                "Calculer la suite de Fibonacci par programmation dynamique mémoïsée en Python",
                "Implémenter un solveur knapsack 0/1 avec matrice de programmation dynamique",
            ],
            [
                "Solve the 0/1 knapsack problem in Python using bottom-up dynamic programming",
                "Implement Fibonacci sequence calculation with memoized dynamic programming in Python",
                "Write a Python dynamic programming optimizer for bounded knapsack",
            ],
            [],
        ),
        (
            "binary_search_avl",
            "Algorithmes & Calcul Haute Performance",
            [
                "Implémenter la recherche dichotomique (binary search) en Python sur un tableau trié",
                "Développer un arbre binaire de recherche auto-équilibré AVL avec rotations en Python",
                "Écrire un module de recherche binaire itérative et récursive en O(log n)",
            ],
            [
                "Implement binary search algorithm in Python for sorted integer lists",
                "Build a self-balancing AVL binary search tree in Python with rotations",
                "Write an O(log n) binary search helper handling duplicate bounds in Python",
            ],
            [],
        ),
        (
            "graph_cycles_topo",
            "Algorithmes & Calcul Haute Performance",
            [
                "Détecter les cycles dans un graphe orienté par parcours DFS et effectuer un tri topologique",
                "Implémenter l'algorithme de Kahn pour le tri topologique d'un graphe DAG en Python",
                "Écrire un détecteur de dépendances circulaires dans un graphe orienté",
            ],
            [
                "Create a Python algorithm to detect cycles in a directed graph using DFS",
                "Implement Kahn topological sort algorithm on a directed acyclic graph in Python",
                "Write BFS and DFS graph traversal utilities in Python",
            ],
            [],
        ),
        (
            "strings_cache",
            "Algorithmes & Calcul Haute Performance",
            [
                "Calculer la distance d'édition de Levenshtein et la plus longue sous-séquence commune en Python",
                "Implémenter un cache LRU en Python avec temps d'accès O(1)",
                "Algorithme glouton de planification d'intervalles maximaux en Python",
            ],
            [
                "Compute Levenshtein edit distance and longest common subsequence in Python",
                "Implement an O(1) LRU cache data structure in Python using doubly linked list",
                "Write a greedy interval scheduling maximization algorithm in Python",
            ],
            [],
        ),
    ],
    "SQL_RELATIONAL": [
        (
            "library_3nf",
            "Bases de Données Relationnelles & SQL",
            [
                "Concevoir une base de données relationnelle SQLite en 3NF pour une bibliothèque avec livres et emprunts",
                "Modéliser le schéma SQLite normalisé 3FN d'une médiathèque avec clés étrangères",
                "Créer les tables SQL d'une bibliothèque et des requêtes de jointure sur les emprunts",
            ],
            [
                "Design a normalized 3NF SQLite relational database schema for a library with books and loans",
                "Create relational SQLite tables for library members, books, and borrowings with foreign keys",
                "Build an SQLite schema for book lending with preset JOIN SQL queries",
            ],
            ["has_sqlite_persistence"],
        ),
        (
            "hospital_3nf",
            "Bases de Données Relationnelles & SQL",
            [
                "Concevoir le schéma relationnel SQLite normalisé 3NF d'un hôpital avec patients et consultations",
                "Modéliser une base SQLite pour clinique médicale avec clés étrangères et requêtes SELECT",
                "Créer la base relationnelle 3FN d'un cabinet médical avec médecins et ordonnances",
            ],
            [
                "Model a 3NF SQLite relational database for a hospital clinic with patients, doctors, and visits",
                "Design a normalized SQLite medical clinic schema with foreign keys and SQL reporting queries",
                "Build relational SQLite tables for clinical consultations and prescriptions",
            ],
            ["has_sqlite_persistence"],
        ),
        (
            "university_3nf",
            "Bases de Données Relationnelles & SQL",
            [
                "Créer un schéma SQLite 3NF pour une université avec tables étudiants, cours et notes",
                "Concevoir une base relationnelle SQLite de scolarité avec agrégations AVG et GROUP BY",
                "Modéliser les tables relationnelles d'un campus universitaire avec clés étrangères",
            ],
            [
                "Create a 3NF SQLite database schema for university students, courses, and grades",
                "Write relational SQLite tables for student transcripts with GROUP BY and AVG queries",
                "Design a normalized academic SQLite schema with foreign key constraints",
            ],
            ["has_sqlite_persistence"],
        ),
        (
            "boutique_sql_3nf",
            "Bases de Données Relationnelles & SQL",
            [
                "Concevoir une base de données SQLite normalisée pour gérer les stocks et commandes d'une petite boutique avec des requêtes SQL",
                "Modéliser un schéma relationnel 3NF pour une boutique marchande avec jointures sur les ventes",
                "Créer les tables SQLite d'un inventaire de magasin avec requêtes analytiques de chiffre d'affaires",
            ],
            [
                "Design a normalized 3NF SQLite schema to track stock and orders for a small shop with SQL queries",
                "Build an SQL query console for an e-commerce store SQLite schema with categories and orders",
                "Model relational SQLite tables for retail inventory, suppliers, and purchase lines",
            ],
            ["has_sqlite_persistence"],
        ),
        (
            "sql_console_explorer",
            "Bases de Données Relationnelles & SQL",
            [
                "Développer une console interactive pour exécuter des requêtes SQL SELECT sur SQLite",
                "Créer un explorateur de tables SQLite affichant le schéma DDL et les résultats tabulaires",
                "Outil web d'interrogation SQL sécurisé contre les injections sur base relationnelle SQLite",
                "console sql interactive sqlite",
            ],
            [
                "Build an interactive SQLite database query tool showing tables and 3NF schema DDL",
                "Create a web SQL console to inspect SQLite schemas and run safe SELECT joins",
                "Develop an SQLite table explorer with preset queries and SQL injection protection",
                "sqlite query tool",
            ],
            ["has_sqlite_persistence"],
        ),
        (
            "fleet_hotel_3nf",
            "Bases de Données Relationnelles & SQL",
            [
                "Schéma relationnel SQLite 3NF pour la réservation de chambres d'hôtel et facturation",
                "Base de données SQLite normalisée pour la gestion de flotte de véhicules et entretiens",
                "Modèle relationnel SQLite sécurisé avec audit des transactions bancaires et clés étrangères",
            ],
            [
                "Design a 3NF SQLite relational database for hotel reservations, rooms, and invoices",
                "Model a normalized SQLite schema for vehicle fleet maintenance and drivers",
                "Create a 3NF SQLite banking database schema with strict foreign keys and security audit queries",
            ],
            ["has_sqlite_persistence"],
        ),
    ],
    "DATASET_ANALYZER": [
        (
            "line_counter",
            "Data Science & Analyse de Données",
            [
                "Développer une application web pour importer un dataset et calculer le nombre total de lignes",
                "Site web pour calculer le total de lignes non vides d'un jeu de données",
                "compter lignes dataset csv",
            ],
            [
                "Make a website for calculating total of lines in a dataset with CSV preview",
                "Make a website for calculating total of lignes in a dataset",
                "Build a web application to upload a dataset and count total rows",
                "dataset line counter",
            ],
            [],
        ),
        (
            "csv_delimiter_inspector",
            "Data Science & Analyse de Données",
            [
                "Construire un analyseur de fichiers CSV détectant le séparateur virgule ou point-virgule",
                "Outil web pour inspecter un fichier TSV et estimer le nombre de colonnes",
            ],
            [
                "Create a CSV dataset analyzer detecting comma, semicolon, and tab delimiters",
                "Build a web TSV inspector estimating column structure and row totals",
            ],
            [],
        ),
        (
            "data_quality_charts",
            "Data Science & Analyse de Données",
            [
                "Outil de profilage de jeux de données tabulaires avec graphiques de métriques",
                "Tableau de bord de qualité CSV affichant statistiques de lignes et valeurs manquantes",
            ],
            [
                "Build a web dataset profiler with tabular row preview and distribution charts",
                "Create a data quality dashboard charting empty lines and populated rows in CSV",
            ],
            ["has_charts"],
        ),
        (
            "word_char_density",
            "Data Science & Analyse de Données",
            [
                "Application web pour compter les mots, caractères et lignes d'un fichier texte brut",
                "Outil en ligne de décompte de mots et lignes pour extraits de logs",
            ],
            [
                "Build a web tool for counting lines, words, and characters in uploaded text files",
                "Web utility measuring word count and line totals across raw text datasets",
            ],
            [],
        ),
        (
            "csv_history_api",
            "Data Science & Analyse de Données",
            [
                "Calculateur en ligne de métriques de qualité pour jeux de données avec historique",
                "API FastAPI pour analyser un fichier CSV et consulter l'historique des comptages",
            ],
            [
                "Create an interactive dataset quality checker with analysis history endpoint",
                "FastAPI dataset inspection service returning row counts and preview records",
            ],
            [],
        ),
        (
            "tabular_paste_preview",
            "Data Science & Analyse de Données",
            [
                "Interface pour coller des données CSV et obtenir instantanément les statistiques par ligne",
                "Visionneuse web de fichiers CSV affichant les 15 premières lignes et le total",
            ],
            [
                "Web service to parse raw pasted CSV text and return line statistics and preview table",
                "Interactive CSV paste box computing total records and tabular row preview",
            ],
            [],
        ),
    ],
    "INTERACTIVE_CALCULATOR": [
        (
            "basic_calc",
            "Calcul & Moteur Mathématique",
            [
                "Créer une calculatrice interactive en ligne avec pavé tactile et historique des calculs",
                "Faire une calculette web moderne pour évaluer des expressions arithmétiques",
                "make a calculatrice",
                "faire une calculatrice",
            ],
            [
                "Make an interactive digital calculator web app with arithmetic keypad buttons",
                "Create an online arithmetic calculator with real-time display and history",
                "make a calculator",
                "online calculator",
            ],
            [],
        ),
        (
            "safe_math_eval",
            "Calcul & Moteur Mathématique",
            [
                "Développer une calculatrice digitale sécurisée supportant les raccourcis clavier",
                "Calculatrice web pour évaluer des formules mathématiques sans division par zéro",
            ],
            [
                "Build a web calculator tool to evaluate math expressions safely with AST parsing",
                "Interactive scientific keypad calculator handling parentheses, powers, and keyboard input",
            ],
            [],
        ),
        (
            "loan_mortgage",
            "Calcul & Moteur Mathématique",
            [
                "Application web interactive de calcul de prêt immobilier avec mensualité et tableau d'amortissement",
                "Calculateur de mensualités d'emprunt affichant le coût total du crédit",
                "calculateur pret immobilier",
            ],
            [
                "Build a financial mortgage and loan payment calculator with monthly amortization table",
                "Create an interactive home loan estimator showing monthly installment and total interest",
                "mortgage loan calculator",
            ],
            ["has_loan_amortization"],
        ),
        (
            "loan_charts",
            "Calcul & Moteur Mathématique",
            [
                "Simulateur interactif de crédit immobilier avec graphique d'évolution et échéancier mensuel",
                "Outil de simulation d'emprunt bancaire avec courbe du capital restant dû",
            ],
            [
                "Web loan amortization calculator with visual remaining balance chart",
                "Interactive credit repayment simulator with monthly schedule and payoff chart",
            ],
            ["has_loan_amortization", "has_charts"],
        ),
        (
            "bmi_health",
            "Calcul & Moteur Mathématique",
            [
                "Créer un calculateur d'IMC et de métabolisme basal avec interprétation santé",
                "Application web de calcul d'indice de masse corporelle et déficit calorique",
            ],
            [
                "Create an interactive BMI and basal metabolic rate calculator web app",
                "Build a calorie deficit and body mass index calculator with health categories",
            ],
            ["has_bmi_metrics"],
        ),
        (
            "unit_tip_converter",
            "Calcul & Moteur Mathématique",
            [
                "Développer un convertisseur d'unités et de devises interactif en ligne",
                "Fais un convertisseur de devises et d'argent en temps réel",
                "Convertisseur de monnaie Euro Dollar Dirham et livre sterling",
                "Calculateur de pourboire, partage d'addition et calcul rapide de TVA",
                "Outil web de conversion de températures, longueurs, poids et monnaies",
                "Convertisseur métrique et impérial interactif avec calcul instantané des unités",
                "Calculateur financier de TVA, remise commerciale et taux d'intérêt",
            ],
            [
                "Build a currency and unit conversion calculator web application",
                "Create a money exchange currency converter for EUR USD MAD and GBP",
                "Create an interactive tip calculator with bill splitting and tax percentages",
                "Online metric unit converter and discount calculator tool",
                "Interactive measurement unit converter for length, mass, and temperature",
                "Web VAT tax and margin calculator with instant formula evaluation",
            ],
            ["has_unit_converter"],
        ),
    ],
    "INTERACTIVE_TODO": [
        (
            "todo_basic",
            "Productivité & Gestion de Tâches",
            [
                "Créer une application de todo list interactive pour ajouter, cocher et supprimer des tâches",
                "make a todo list",
                "todo list simple",
            ],
            [
                "Make a todo list web app with add, completion toggle, and delete buttons",
                "make a todo app",
                "todo app",
            ],
            [],
        ),
        (
            "todo_priorities",
            "Productivité & Gestion de Tâches",
            [
                "Gestionnaire de tâches quotidiennes avec niveaux de priorité haute, moyenne et basse",
                "Application web de liste de tâches avec barre de progression et filtres de statut",
            ],
            [
                "Build a personal task manager with priority badges and status filters",
                "Create an interactive daily checklist web app with remaining tasks counter",
            ],
            ["has_search_filter"],
        ),
        (
            "kanban_sprint",
            "Productivité & Gestion de Tâches",
            [
                "Créer un tableau Kanban interactif pour gérer les tâches d'un sprint en colonnes",
                "tableau kanban taches",
            ],
            [
                "Build an interactive Kanban sprint board web app with Backlog, In Progress, Review, and Done columns",
                "kanban board app",
            ],
            ["has_kanban_board", "has_search_filter"],
        ),
        (
            "kanban_columns_filter",
            "Productivité & Gestion de Tâches",
            [
                "Application web de tableau Kanban avec colonnes À faire, En cours et Terminé",
                "Gestionnaire de backlog agile permettant de déplacer les tâches entre colonnes",
            ],
            [
                "Create a web Kanban task tracker allowing quick moves across columns and priority filtering",
                "Modern sprint task board with drag-and-drop columns and progress analytics",
            ],
            ["has_kanban_board", "has_charts"],
        ),
        (
            "errand_checklist",
            "Productivité & Gestion de Tâches",
            [
                "Checklist interactive de tâches personnelles avec échéances et étiquettes",
                "Outil de suivi des corvées et tâches domestiques avec cases à cocher",
            ],
            [
                "Simple interactive checklist application for errands and personal reminders",
                "Task organizer app with completion checkbox toggle and quick delete",
            ],
            [],
        ),
        (
            "bug_triage_todo",
            "Productivité & Gestion de Tâches",
            [
                "Tableau de suivi des actions correctives d'équipe avec filtrage par urgence",
                "Gestionnaire de tâches collaboratif avec statistiques d'avancement",
            ],
            [
                "Team action items todo tracker with priority search and completion bar",
                "Web task queue manager supporting active vs completed filtering",
            ],
            ["has_search_filter"],
        ),
    ],
    "PHOTO_CAROUSEL": [
        (
            "photo_gallery",
            "Photographie & Médias Numériques",
            [
                "Créer un carrousel photo interactif avec boutons suivant, précédent et ruban de miniatures",
                "carrousel photo",
                "galerie photos",
            ],
            [
                "Make a photo carousel web app with next/previous controls, dot indicators, and thumbnails",
                "make a photo carousel",
                "image slider",
            ],
            [],
        ),
        (
            "photo_autoplay_upload",
            "Photographie & Médias Numériques",
            [
                "Construire un diaporama d'images responsive avec lecture automatique et indicateurs à puces",
                "Galerie photo en carrousel avec formulaire d'ajout de nouveaux clichés",
            ],
            [
                "Build a responsive image slider gallery with timed autoplay and pause on hover",
                "Create an interactive photo slideshow with upload form and captions",
            ],
            [],
        ),
        (
            "photo_exhibition",
            "Photographie & Médias Numériques",
            [
                "Visionneuse de photographies haute définition avec mode plein écran et navigation clavier",
                "Album photo web en diaporama pour photographe paysagiste",
            ],
            [
                "Fullscreen photography exhibition carousel with keyboard navigation and category tags",
                "Digital picture gallery slider displaying photographer metadata and slide counter",
            ],
            [],
        ),
        (
            "video_gallery",
            "Photographie & Médias Numériques",
            [
                "Créer un carrousel vidéo interactif avec lecteur vidéo HTML5 et miniatures",
                "carrousel video",
                "galerie video",
            ],
            [
                "Make a website for video carousel with interactive MP4 player and thumbnail strip",
                "Make a website for video carrousel",
                "video carousel",
                "video slider",
            ],
            ["has_video_media"],
        ),
        (
            "video_mp4_upload",
            "Photographie & Médias Numériques",
            [
                "Développer une galerie vidéo en carrousel pour lire des flux MP4 et ajouter des vidéos",
                "Slider vidéo plein écran avec contrôle de lecture, durée et barre de progression",
            ],
            [
                "Build an interactive video gallery carousel with play/pause controls and clip upload form",
                "Streaming video carousel web app wired to /api/v1/videos with poster thumbnails",
            ],
            ["has_video_media"],
        ),
        (
            "video_reel_player",
            "Photographie & Médias Numériques",
            [
                "Carrousel multimédia de bandes-annonces vidéo avec lecture en boucle et vignettes",
                "Lecteur de clips vidéo en diaporama avec ajout d'URL MP4",
            ],
            [
                "Interactive MP4 video reel slider with duration badges and creator attribution",
                "Media carousel gallery for short video clips with fullscreen player toggle",
            ],
            ["has_video_media"],
        ),
    ],
    "WEATHER_DASHBOARD": [
        (
            "weather_forecast_5day",
            "Météorologie & Climat",
            [
                "Créer un dashboard météo interactif avec recherche de villes et prévisions sur 5 jours",
                "dashboard meteo",
                "previsions meteo",
            ],
            [
                "Build an interactive weather dashboard with 5-day forecast and city search",
                "weather dashboard",
                "weather forecast app",
            ],
            ["has_search_filter"],
        ),
        (
            "weather_climate_metrics",
            "Météorologie & Climat",
            [
                "Application de bulletin météo affichant température, humidité, vent et indice UV",
                "Station météo en ligne indiquant pression atmosphérique et ressenti thermique",
            ],
            [
                "Create a live climate forecast portal showing temperature, humidity, and wind speed",
                "Real-time meteorological widget displaying barometric pressure and UV index",
            ],
            [],
        ),
        (
            "weather_city_selector",
            "Météorologie & Climat",
            [
                "Portail météo mondial avec sélecteur de ville et icônes de ciel dynamique",
                "Comparateur de météo urbaine affichant ensoleillement et précipitations",
            ],
            [
                "Weather tracking web app with multi-city selector and atmospheric condition icons",
                "Interactive city forecast explorer backed by FastAPI /api/v1/meteo endpoints",
            ],
            ["has_search_filter"],
        ),
        (
            "weather_charts_trends",
            "Météorologie & Climat",
            [
                "Tableau de bord climatique avec graphiques de températures et tendances hebdomadaires",
                "Moniteur de prévisions météorologiques affichant courbes de température max et min",
            ],
            [
                "Climate analytics dashboard charting weekly temperature highs, lows, and rainfall",
                "Forecast monitor showing 5-day weather trends and graphical thermal curves",
            ],
            ["has_charts"],
        ),
        (
            "weather_travel_outlook",
            "Météorologie & Climat",
            [
                "Bulletin météo de voyage avec prévisions multi-jours pour plusieurs capitales",
                "Application web de consultation météo rapide pour déplacements",
            ],
            [
                "Travel weather outlook web app summarizing 5-day sky conditions across world cities",
                "Clean meteorological bulletin page showing sunny, cloudy, and rainy city forecasts",
            ],
            [],
        ),
    ],
    "COUNTDOWN_POMODORO": [
        (
            "pomodoro_cycles",
            "Productivité & Gestion du Temps",
            [
                "Créer un minuteur Pomodoro interactif avec cycles travail 25 minutes et pauses 5 minutes",
                "minuteur pomodoro",
            ],
            [
                "Build a Pomodoro focus timer web app with 25-minute work and break cycles",
                "pomodoro timer",
            ],
            [],
        ),
        (
            "pomodoro_session_log",
            "Productivité & Gestion du Temps",
            [
                "Application chronomètre focus avec compte à rebours, pause, reset et historique des sessions",
                "Minuteur d'hyperfocus enregistrant chaque session de travail terminée via API",
            ],
            [
                "Create an interval countdown timer for deep study sessions with session history log",
                "Pomodoro productivity clock logging completed focus intervals to FastAPI",
            ],
            [],
        ),
        (
            "pomodoro_stopwatch_controls",
            "Productivité & Gestion du Temps",
            [
                "Outil de gestion du temps Pomodoro avec cadran numérique et boutons démarrer ou pause",
                "chronometre focus",
            ],
            [
                "Minimalist Pomodoro stopwatch with start, pause, reset, and task label",
                "focus countdown timer",
            ],
            [],
        ),
        (
            "pomodoro_study_breaks",
            "Productivité & Gestion du Temps",
            [
                "Chronomètre de révision alternant blocs de travail et pauses courtes ou longues",
                "Application de productivité par intervalles chronométrés de 25m et 15m",
            ],
            [
                "Study sprint countdown clock switching between work, short break, and long break",
                "Work and break interval timer web application with visual time display",
            ],
            [],
        ),
        (
            "pomodoro_stats_chart",
            "Productivité & Gestion du Temps",
            [
                "Minuteur Pomodoro avec suivi graphique des blocs de concentration quotidiens",
                "Tracker de sessions Pomodoro affichant statistiques d'attention",
            ],
            [
                "Pomodoro session timer with productivity charts tracking completed focus sprints",
                "Focus timer dashboard visualizing daily work intervals and break ratios",
            ],
            ["has_charts"],
        ),
    ],
    "ECOMMERCE_CATALOG": [
        (
            "shop_cart_drawer",
            "Commerce & Vente en Ligne",
            [
                "Créer une boutique en ligne e-commerce avec catalogue produits et panier interactif",
                "boutique en ligne panier",
            ],
            [
                "Build an e-commerce product catalog storefront with interactive shopping cart drawer",
                "ecommerce store cart",
            ],
            ["has_search_filter"],
        ),
        (
            "shop_checkout_vat",
            "Commerce & Vente en Ligne",
            [
                "Application e-commerce responsive avec tiroir panier, calcul TVA et validation de commande",
                "site ecommerce",
            ],
            [
                "Create an online shopping store app with category filters, cart total, and checkout",
                "online shop with cart",
            ],
            ["has_search_filter"],
        ),
        (
            "shop_qty_ratings",
            "Commerce & Vente en Ligne",
            [
                "Catalogue marchand en ligne permettant d'ajouter des articles au panier et ajuster les quantités",
                "Vitrine e-commerce affichant notes clients, prix unitaires et compteur du panier",
            ],
            [
                "Develop a retail web store with add-to-cart controls and order confirmation endpoint",
                "Online storefront showing product cards, ratings, and live shopping basket quantity",
            ],
            [],
        ),
        (
            "shop_fashion_tech",
            "Commerce & Vente en Ligne",
            [
                "Magasin en ligne pour vendre des vêtements et accessoires avec panier coulissant",
                "Catalogue e-commerce interactif avec filtres de rayon et passage en caisse",
            ],
            [
                "Interactive online boutique catalog with shopping bag drawer and order summary",
                "E-commerce storefront web app wired to /api/v1/produits and /api/v1/panier/commander",
            ],
            ["has_search_filter"],
        ),
        (
            "shop_secure",
            "Commerce & Vente en Ligne",
            [
                "Boutique e-commerce sécurisée avec panier d'achat et validation de commande authentifiée par token",
                "Plateforme de vente en ligne avec gestion de panier et authentification JWT OWASP",
            ],
            [
                "Secure e-commerce storefront with shopping cart checkout protected by JWT authentication",
                "Online shop with interactive cart and API key guarded order submission",
            ],
            ["has_auth_security"],
        ),
    ],
    "QUIZ_APP": [
        (
            "quiz_qcm_live",
            "Éducation & Quiz Interactif",
            [
                "Créer une application de quiz interactif QCM avec score en direct et explications",
                "quiz interactif qcm",
            ],
            [
                "Build an interactive multiple choice quiz app with live score and instant explanations",
                "quiz app",
            ],
            [],
        ),
        (
            "quiz_progress_bilan",
            "Éducation & Quiz Interactif",
            [
                "Questionnaire à choix multiples en ligne avec barre de progression et bilan final",
                "application quiz",
            ],
            [
                "Create an online trivia quiz application with progress counter and final results screen",
                "trivia quiz",
            ],
            [],
        ),
        (
            "quiz_flashcards",
            "Éducation & Quiz Interactif",
            [
                "Application éducative de révision par flashcards et questions à choix multiples",
                "Outil d'entraînement par cartes mémoire et QCM interactif avec score",
            ],
            [
                "Interactive flashcard study quiz web app with answer verification",
                "Flashcard learning and multiple choice knowledge quiz platform",
            ],
            [],
        ),
        (
            "quiz_interview_prep",
            "Éducation & Quiz Interactif",
            [
                "Quiz technique de préparation aux entretiens avec correction immédiate vert ou rouge",
                "Test de connaissances informatique interactif connecté à FastAPI",
            ],
            [
                "Technical trivia quiz app validating user selections against /api/v1/quiz/valider",
                "Interactive developer assessment QCM app with didactic feedback",
            ],
            [],
        ),
        (
            "quiz_analytics",
            "Éducation & Quiz Interactif",
            [
                "Plateforme QCM en ligne affichant le score cumulé et un graphique de réussite",
                "Application de quiz scolaire avec statistiques de réponses correctes",
            ],
            [
                "Educational trivia quiz portal with score breakdown chart and restart option",
                "Online knowledge check quiz displaying point totals and accuracy chart",
            ],
            ["has_charts"],
        ),
    ],
    "WEB_SHOWCASE": [
        (
            "showcase_agency",
            "Web & Communication Digitale",
            [
                "Créer un site web vitrine moderne avec section hero et formulaire de contact pour une agence digitale",
                "Site vitrine portfolio pour un studio d'architecture d'intérieur avec galerie filtrable et contact",
                "Landing page élégante pour une startup technologique avec présentation des prestations",
                "site vitrine agence",
            ],
            [
                "Build a modern showcase website with hero section and contact form for a digital agency",
                "Create a sleek portfolio website for a boutique architecture studio with project grid and contact form",
                "Responsive showcase landing page for a design boutique with team bios and inquiry form",
                "showcase website portfolio",
            ],
            ["has_contact_form", "has_search_filter"],
        ),
        (
            "showcase_bakery",
            "Commerce & Artisanat Alimentaire",
            [
                "Créer un site web vitrine pour une boulangerie artisanale présentant pains bio et pâtisseries",
                "Site internet élégant pour une pâtisserie salon de thé avec carte et formulaire de contact",
                "fais un site web pour une boulangerie",
            ],
            [
                "Make a showcase website for an artisan bakery and pastry shop with product highlights",
                "Build a bakery showcase landing page featuring sourdough breads and contact form",
                "make a website for a bakery",
            ],
            ["has_contact_form"],
        ),
        (
            "showcase_lawyer",
            "Services Juridiques & Droit",
            [
                "Créer un site vitrine professionnel pour un cabinet d'avocats avec domaines d'expertise et contact",
                "Site web pour un avocat au barreau présentant ses services juridiques et prise de rendez-vous",
                "fais un site vitrine pour un avocat",
            ],
            [
                "Create a showcase website for a boutique law firm highlighting legal practice areas and contact form",
                "Build a modern website for a lawyer with case consultation form",
                "showcase website lawyer",
            ],
            ["has_contact_form"],
        ),
        (
            "showcase_restaurant",
            "Restauration & Gastronomie",
            [
                "Site internet vitrine élégant pour un restaurant gastronomique avec menu du chef et contact",
                "Page vitrine pour un restaurant traditionnel présentant les plats et demandes de réservation",
            ],
            [
                "Build an elegant showcase website for a fine dining restaurant with menu and contact form",
                "Create a bistro showcase site displaying signature dishes and inquiry form",
            ],
            ["has_contact_form"],
        ),
        (
            "showcase_realestate_fitness_health",
            "Immobilier & Gestion Locative",
            [
                "Site vitrine pour une agence immobilière de prestige présentant les biens et formulaire de contact",
                "Application web vitrine avec SQLite pour présenter et filtrer un portfolio artistique",
            ],
            [
                "Showcase website for a boutique real estate brokerage with featured properties and contact form",
                "Portfolio showcase web app backed by SQLite to present and filter creative projects",
            ],
            ["has_contact_form", "has_search_filter"],
        ),
        (
            "showcase_fitness",
            "Sport & Fitness",
            [
                "Site vitrine moderne pour un club de fitness et salle de musculation avec tarifs et contact",
            ],
            [
                "Modern showcase website for a boutique gym and fitness studio with membership info",
            ],
            ["has_contact_form"],
        ),
        (
            "showcase_hotel",
            "Hôtellerie & Tourisme",
            [
                "Site web vitrine pour un hôtel de charme présentant les suites et formulaire de demande",
            ],
            [
                "Showcase website for a boutique hotel displaying rooms and guest contact form",
            ],
            ["has_contact_form"],
        ),
        (
            "showcase_medical",
            "Santé & Soins Médicaux",
            [
                "Site vitrine pour une clinique dentaire présentant l'équipe médicale et les horaires",
                "Créer un site web pour un cabinet médical avec prise de contact et spécialités",
                "Site vitrine pour un centre de santé nommé Clinique Horizon présentant les praticiens",
            ],
            [
                "Medical clinic showcase website featuring practitioners, opening hours, and contact form",
                "Build a website for a dental clinic called Bright Smile with practitioner bios and contact form",
            ],
            ["has_contact_form"],
        ),
        (
            "showcase_education",
            "Système d'Information Universitaire",
            [
                "Créer un site web pour une école supérieure présentant les formations et admissions",
                "Site vitrine pour un institut d'ingénierie nommé Polytech Horizon avec programmes et contact",
                "Développer un portail web pour une université ou académie présentant les campus et cursus",
                "Site web officiel pour une école d'informatique appelée Campus Tech avec brochures et contact",
            ],
            [
                "Build a showcase website for an engineering school featuring degree programs and admissions",
                "Create a university campus website called Horizon Institute displaying faculties and inquiry form",
                "Design a website for an academy or training institute presenting courses and contact details",
            ],
            ["has_contact_form"],
        ),
        (
            "showcase_cybersecurity",
            "Cybersécurité & Authentification",
            [
                "Site vitrine pour un cabinet de conseil en cybersécurité présentant les audits et la conformité",
                "Créer une page de présentation pour une entreprise de sécurité informatique et pentest",
            ],
            [
                "Showcase website for an enterprise cybersecurity consultancy highlighting audits and compliance",
                "Create a corporate web portal for an infosec advisory firm with service tiers and contact form",
            ],
            ["has_contact_form"],
        ),
        (
            "showcase_coffee",
            "Restauration & Gastronomie",
            [
                "Créer un site web pour un café artisanal et salon de thé présentant la carte et les horaires",
                "Site vitrine pour un coffee shop nommé Café Lumière avec boissons signature et contact",
            ],
            [
                "Showcase website for an artisan coffee shop displaying specialty roasts and inquiry form",
                "Build a website for a boutique bistro cafe called Roast & Bloom with menu and contact section",
            ],
            ["has_contact_form"],
        ),
        (
            "showcase_library",
            "Culture & Gestion de Bibliothèque",
            [
                "Site vitrine pour une médiathèque municipale présentant les collections, horaires et événements",
                "Créer un site web pour un musée d'art contemporain avec expositions et formulaire de contact",
            ],
            [
                "Showcase website for a city public library displaying reading programs, catalog highlights, and hours",
                "Build a website for a contemporary art museum featuring exhibitions and visitor inquiry form",
            ],
            ["has_contact_form"],
        ),
    ],
    "REST_API_CRUD": [
        (
            "crud_university",
            "Système d'Information Universitaire",
            [
                "Créer une API REST FastAPI avec SQLite pour la gestion des étudiants, filières et notes",
                "Développer un backend CRUD universitaire calculant la moyenne des étudiants",
                "Application de gestion pour une école supérieure gérant les inscriptions, cours et notes en SQLite",
            ],
            [
                "Build a FastAPI REST API with SQLite for university students, courses, and grades",
                "Create a student management CRUD API service with Pydantic validation",
            ],
            ["has_sqlite_persistence"],
        ),
        (
            "crud_library",
            "Culture & Gestion de Bibliothèque",
            [
                "Créer une application de gestion pour une bibliothèque et ses emprunts de livres en SQLite",
                "Développer une API REST de gestion de médiathèque pour cataloguer les ouvrages et adhérents",
            ],
            [
                "Build a library management REST API tracking books, members, and loan due dates in SQLite",
            ],
            ["has_sqlite_persistence"],
        ),
        (
            "crud_inventory",
            "Commerce & Gestion de Stocks",
            [
                "Créer une API REST FastAPI et SQLite pour gérer un inventaire e-commerce de produits et stocks",
                "Service backend CRUD de gestion des stocks avec alertes de seuil et catégories",
            ],
            [
                "Build a FastAPI REST API for managing an e-commerce product inventory with SQLite persistence",
                "Create a warehouse stock and product inventory REST CRUD API with Pydantic schemas",
            ],
            ["has_sqlite_persistence"],
        ),
        (
            "crud_pharmacy",
            "Santé & Pharmacie",
            [
                "Développer un logiciel API REST pour une pharmacie gérant médicaments, stocks et ordonnances",
                "Application CRUD FastAPI pour officine pharmaceutique avec SQLite",
            ],
            [
                "Create a FastAPI pharmacy management REST API tracking medicines, stock, and prescriptions",
                "Build a drugstore inventory CRUD service with Pydantic and SQLite",
            ],
            ["has_sqlite_persistence"],
        ),
        (
            "crud_vet",
            "Santé & Soins Médicaux",
            [
                "Créer une API REST de gestion d'animaux, consultations et vaccins pour une clinique vétérinaire",
                "Backend CRUD FastAPI pour cabinet médical ou clinique vétérinaire avec dossiers patients",
            ],
            [
                "Build a REST API for a veterinary clinic managing pets, consultations, and vaccines",
                "Create a medical clinic patient and appointment CRUD API using FastAPI and SQLite",
            ],
            ["has_sqlite_persistence"],
        ),
        (
            "crud_garage",
            "Automobile & Réparation",
            [
                "Développer une application API REST pour un garage automobile avec interventions et devis",
                "Logiciel de gestion d'atelier mécanique avec suivi des réparations en SQLite",
            ],
            [
                "Build a car repair garage management REST API tracking work orders and estimates",
                "Create an automotive workshop CRUD backend with FastAPI and SQLite",
            ],
            ["has_sqlite_persistence"],
        ),
        (
            "crud_realestate",
            "Immobilier & Gestion Locative",
            [
                "API REST FastAPI pour agence immobilière gérant les biens, loyers et filtres de recherche",
                "Logiciel de gestion locative CRUD avec appartements et baux en SQLite",
            ],
            [
                "Develop a real estate property rental REST API with price and surface filtering in SQLite",
                "Create a property management CRUD backend for apartments and leases",
            ],
            ["has_sqlite_persistence", "has_search_filter"],
        ),
        (
            "crud_fitness",
            "Sport & Fitness",
            [
                "Application API REST pour salle de sport gérant abonnements fitness et séances",
                "Backend CRUD pour club de sport et suivi des entraînements musculation",
            ],
            [
                "Build a gym membership and fitness workout tracking REST API with SQLite",
                "Create a sports club subscription management CRUD service in FastAPI",
            ],
            ["has_sqlite_persistence"],
        ),
        (
            "crud_habits",
            "Santé, Sport & Habitudes",
            [
                "Application de suivi d'habitudes quotidiennes avec calcul de séries et progression",
                "Tracker d'habitudes et routines de bien-être avec API FastAPI et graphiques",
            ],
            [
                "Build a daily habit tracker app with streak counters, progress bars, and REST API",
                "Create a personal routine and healthy habits tracking backend with SQLite",
            ],
            ["has_sqlite_persistence", "has_charts"],
        ),
        (
            "crud_finance",
            "Banque & Finances",
            [
                "Application de suivi des finances personnelles, budget et dépenses avec calcul du solde",
                "API REST bancaire sécurisée avec authentification JWT, virements et protection OWASP",
            ],
            [
                "Build a personal finance and budget expense tracker API with balance calculation",
                "Create a secure banking transactions REST API with JWT authentication and SQLite",
            ],
            ["has_sqlite_persistence"],
        ),
        (
            "crud_notes",
            "Productivité & Prise de Notes",
            [
                "Application de prise de notes Markdown avec étiquettes, recherche et sauvegarde SQLite",
                "Carnet de documentation personnelle en Markdown avec API CRUD FastAPI",
            ],
            [
                "Build a markdown note taking app with live preview, tags, and search filters",
                "Create a personal knowledge base and markdown notes REST API in SQLite",
            ],
            ["has_sqlite_persistence", "has_search_filter"],
        ),
        (
            "crud_library",
            "Culture & Gestion de Bibliothèque",
            [
                "API REST de bibliothèque pour gérer le catalogue de livres, adhérents et emprunts",
                "Service CRUD FastAPI pour médiathèque avec suivi des restitutions",
            ],
            [
                "Create a library management REST API for books, members, and loan tracking",
                "Build a FastAPI CRUD backend for book borrowing and catalog search",
            ],
            ["has_sqlite_persistence"],
        ),
        (
            "crud_hotel_fleet_hr",
            "Hôtellerie & Tourisme",
            [
                "API REST de réservation de chambres d'hôtel avec disponibilités et tarifs",
                "Backend CRUD hôtelier en FastAPI et SQLite",
            ],
            [
                "Build a hotel room reservation and guest booking REST API with SQLite",
                "Create a hospitality CRUD service for rooms and stays",
            ],
            ["has_sqlite_persistence"],
        ),
        (
            "crud_fleet",
            "Transport & Gestion de Flotte",
            [
                "Service backend FastAPI de gestion de parc automobile avec véhicules et alertes maintenance",
            ],
            [
                "Build a vehicle fleet management REST API tracking mileage and maintenance alerts",
            ],
            ["has_sqlite_persistence"],
        ),
        (
            "crud_hr",
            "Ressources Humaines & Recrutement",
            [
                "API REST de recrutement RH pour candidatures, entretiens et contrôle d'accès sécurisé",
                "Application CRUD de gestion des employés et candidatures avec authentification par token",
            ],
            [
                "Create an HR recruitment REST API for candidates and interviews protected by token auth",
                "Build a secure employee and applicant tracking CRUD backend with RBAC authentication",
            ],
            ["has_sqlite_persistence", "has_auth_security"],
        ),
        (
            "crud_restaurant",
            "Restauration & Gastronomie",
            [
                "API REST de gestion des plats et commandes d'un restaurant avec filtres végétariens",
            ],
            [
                "Build a restaurant dish catalog and menu management REST API with search filters",
            ],
            ["has_sqlite_persistence", "has_search_filter"],
        ),
        (
            "crud_legal",
            "Services Juridiques & Droit",
            [
                "API REST sécurisée pour cabinet d'avocats gérant les dossiers juridiques et clients avec JWT",
            ],
            [
                "Develop a secure FastAPI legal case management CRUD API for law firms with API key auth",
            ],
            ["has_sqlite_persistence", "has_auth_security"],
        ),
        (
            "crud_bakery",
            "Commerce & Artisanat Alimentaire",
            [
                "API REST de gestion des stocks et fournées pour une boulangerie pâtisserie en SQLite",
            ],
            [
                "Build a bakery product batch and stock CRUD REST API using FastAPI and SQLite",
            ],
            ["has_sqlite_persistence"],
        ),
        (
            "crud_security",
            "Cybersécurité & Authentification",
            [
                "API REST sécurisée de gestion de coffre de mots de passe avec chiffrement et clé API OWASP",
                "Service backend d'authentification par jeton JWT, RBAC et audit de sécurité",
            ],
            [
                "Build a secure password vault REST API with encryption, API key guard, and OWASP validation",
                "Create a JWT authentication and role-based access control FastAPI microservice",
            ],
            ["has_sqlite_persistence", "has_auth_security"],
        ),
        (
            "crud_media_iot",
            "Système d'Information Général",
            [
                "Application web de lecteur audio avec API REST de gestion des playlists et morceaux",
                "API REST de collecte de capteurs de température IoT avec stockage SQLite et alertes",
            ],
            [
                "Build an audio playlist and music player web app backed by FastAPI REST endpoints",
                "Create an IoT temperature sensor telemetry REST API with SQLite storage and threshold alerts",
            ],
            ["has_sqlite_persistence"],
        ),
    ],
}

FR_WRAPPERS = [
    "{core}",
    "Peux-tu {lower_core} ?",
    "J'ai besoin de {lower_core}",
    "Merci de concevoir {lower_core}",
    "Développe {lower_core} avec une architecture propre",
]

EN_WRAPPERS = [
    "{core}",
    "Can you {lower_core}?",
    "I need you to {lower_core}",
    "Please {lower_core}",
    "Develop {lower_core} with clean Pydantic validation",
]


def _load_holdout_norms() -> Set[str]:
    if not HOLDOUT_FILE.exists():
        return set()
    try:
        items = json.loads(HOLDOUT_FILE.read_text(encoding="utf-8"))
        return {_norm(it["prompt"]) for it in items}
    except Exception:
        return set()


def _lower_first(s: str) -> str:
    if not s:
        return s
    # Conserve les acronymes majuscules (SQL, API, CSV, FastAPI, etc.)
    if len(s) >= 2 and s[:2].isupper():
        return s
    return s[0].lower() + s[1:]


def generate_comprehensive_cases() -> List[Dict[str, Any]]:
    """Génère un corpus équilibré et structuré (~2 500–3 500 exemples uniques) sans fuite."""
    dataset: List[Dict[str, Any]] = []
    seen: Set[str] = set()
    holdout_norms = _load_holdout_norms()

    for archetype, stems in STEM_BANK.items():
        arch_pattern = ARCH_MAPPING[archetype]

        for group_id, domain, fr_list, en_list, explicit_caps in stems:
            core_group = f"{archetype}:{group_id}"

            # Générer des paraphrases françaises structurées
            for idx, core in enumerate(fr_list):
                is_short = len(core.split()) <= 4
                wrappers = [FR_WRAPPERS[0]] if is_short else FR_WRAPPERS[:4]
                for w_idx, wrap in enumerate(wrappers):
                    if w_idx == 0:
                        text = core
                    else:
                        text = wrap.format(core=core, lower_core=_lower_first(core))
                    normed = _norm(text)
                    if len(normed) < 6 or normed in seen or normed in holdout_norms:
                        continue
                    caps, sec_tier = infer_capabilities_and_security(text, archetype, explicit_caps)
                    dataset.append({
                        "prompt": text,
                        "task_type": archetype,
                        "architecture_pattern": arch_pattern,
                        "domain": domain,
                        "capabilities": caps,
                        "security_tier": sec_tier,
                        "core_group": core_group,
                        "source": "offline_short" if is_short else "offline_diverse_fr",
                    })
                    seen.add(normed)

            # Générer des paraphrases anglaises structurées
            for idx, core in enumerate(en_list):
                is_short = len(core.split()) <= 4
                wrappers = [EN_WRAPPERS[0]] if is_short else EN_WRAPPERS[:4]
                for w_idx, wrap in enumerate(wrappers):
                    if w_idx == 0:
                        text = core
                    else:
                        text = wrap.format(core=core, lower_core=_lower_first(core))
                    normed = _norm(text)
                    if len(normed) < 6 or normed in seen or normed in holdout_norms:
                        continue
                    caps, sec_tier = infer_capabilities_and_security(text, archetype, explicit_caps)
                    dataset.append({
                        "prompt": text,
                        "task_type": archetype,
                        "architecture_pattern": arch_pattern,
                        "domain": domain,
                        "capabilities": caps,
                        "security_tier": sec_tier,
                        "core_group": core_group,
                        "source": "offline_short" if is_short else "offline_diverse_en",
                    })
                    seen.add(normed)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(json.dumps(dataset, indent=2, ensure_ascii=False), encoding="utf-8")
    logger.info(f"[✓] {len(dataset):,} cas diversifiés générés et enregistrés dans {OUTPUT_FILE}")
    return dataset


if __name__ == "__main__":
    generate_comprehensive_cases()
