"""Script d'entraînement leak-free et d'évaluation multi-têtes du modèle IA propre.

Agrège et déduplique les sources (corpus hors-ligne diversifié, cas Gemini, apprentissage actif,
prompts académiques, MBPP, HumanEval nettoyé, schémas relationnels Spider, User Stories CSV, FNFC),
remplace la duplication physique par `sample_weight`, évalue via `StratifiedGroupKFold(5)` groupé
par racine (`core_group`) et valide hors-échantillon sur `data/eval/holdout_prompts.json`.
"""
from __future__ import annotations

import json
import re
import sys
import time
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

# Ajouter la racine du projet au sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import joblib
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import GroupKFold, StratifiedGroupKFold
from sklearn.pipeline import Pipeline

from models.classifier import (
    KNOWN_CAPABILITIES,
    SoftwareClassifierModel,
    _build_calibrated_ensemble,
    _build_hybrid_feature_extractor,
)
from models.nlp_engine import detect_domain_from_prompt
from scripts.generate_offline_dataset import ARCH_MAPPING, infer_capabilities_and_security

DATA_DIR = BASE_DIR / "data"
EXTERNAL_DIR = DATA_DIR / "external"
SAMPLE_PATH = DATA_DIR / "sample" / "software_prompts.json"
GEMINI_CASES_PATH = DATA_DIR / "sample" / "gemini_generated_cases.json"
COMPREHENSIVE_OFFLINE_PATH = DATA_DIR / "sample" / "comprehensive_offline_cases.json"
ACTIVE_SAMPLES_PATH = DATA_DIR / "sample" / "active_learning_samples.json"
HOLDOUT_PATH = DATA_DIR / "eval" / "holdout_prompts.json"
MODEL_PATH = BASE_DIR / "models" / "software_model.joblib"

ARCHETYPE_DEFAULT_DOMAINS: Dict[str, str] = {
    "ALGO_COMPUTE": "Algorithmes & Calcul Haute Performance",
    "SQL_RELATIONAL": "Bases de Données Relationnelles & SQL",
    "DATASET_ANALYZER": "Data Science & Analyse de Données",
    "INTERACTIVE_CALCULATOR": "Calcul & Moteur Mathématique",
    "INTERACTIVE_TODO": "Productivité & Gestion de Tâches",
    "PHOTO_CAROUSEL": "Photographie & Médias Numériques",
    "WEATHER_DASHBOARD": "Météorologie & Climat",
    "COUNTDOWN_POMODORO": "Productivité & Gestion du Temps",
    "ECOMMERCE_CATALOG": "Commerce & Vente en Ligne",
    "QUIZ_APP": "Éducation & Quiz Interactif",
    "WEB_SHOWCASE": "Web & Communication Digitale",
    "REST_API_CRUD": "Système d'Information Général",
}

COARSE_DOMAINS = {
    "",
    "Ingénierie Logicielle & Services Web",
    "Ingénierie Logicielle",
    "Général",
    "Système d'Information Général",
}


def _normalize_key(text: str) -> str:
    clean = unicodedata.normalize("NFKD", text).encode("ASCII", "ignore").decode("utf-8").lower()
    return re.sub(r"\s+", " ", clean).strip()


def _stem_group_key(prompt: str, task_type: str) -> str:
    """Calcule une clé de regroupement par racine pour éviter les fuites de paraphrases en CV."""
    norm = _normalize_key(prompt)
    tokens = re.findall(r"[a-z0-9]{3,}", norm)
    stop = {
        "the", "and", "for", "with", "that", "this", "from", "make", "build", "create",
        "develop", "please", "can", "you", "need", "want", "hey", "team", "pouvez",
        "vous", "creer", "faire", "peux", "une", "des", "les", "pour", "avec", "dans",
        "application", "web", "interactive", "interactif", "system", "app", "modern", "sleek",
    }
    sig = [t for t in tokens if t not in stop][:6]
    if not sig:
        sig = tokens[:5]
    return f"{task_type}:{'_'.join(sig)}"


def canonicalize_domain(raw_domain: Optional[str], prompt: str, task_type: str) -> str:
    """Aligne le domaine sur le vocabulaire canonique des ~30 domaines métier fins."""
    raw = (raw_domain or "").strip()
    if task_type in ARCHETYPE_DEFAULT_DOMAINS and task_type not in ("REST_API_CRUD", "WEB_SHOWCASE"):
        return ARCHETYPE_DEFAULT_DOMAINS[task_type]

    nlp_dom = detect_domain_from_prompt(prompt)
    if nlp_dom != "Système d'Information Général":
        if task_type == "WEB_SHOWCASE" and nlp_dom == "Photographie & Médias Numériques":
            return "Web & Communication Digitale"
        return nlp_dom

    if raw and raw not in COARSE_DOMAINS:
        low = _normalize_key(raw)
        if "universit" in low or "academ" in low or "scolar" in low or "etudiant" in low:
            return "Système d'Information Universitaire"
        if "bibliotheq" in low or "mediatheq" in low or "livre" in low:
            return "Culture & Gestion de Bibliothèque"
        if "stock" in low or "inventaire" in low or "commerce" in low or "facturation" in low:
            return "Commerce & Gestion de Stocks"
        if "sante" in low or "medic" in low or "hopital" in low or "biologie" in low:
            return "Santé & Soins Médicaux"
        if "pharmaci" in low:
            return "Santé & Pharmacie"
        if "immobili" in low or "logement" in low:
            return "Immobilier & Gestion Locative"
        if "hotel" in low or "tourisme" in low:
            return "Hôtellerie & Tourisme"
        if "transport" in low or "flotte" in low or "logist" in low:
            return "Transport & Gestion de Flotte"
        if "ressources humaines" in low or "recrutement" in low:
            return "Ressources Humaines & Recrutement"
        if "banque" in low or "financ" in low:
            return "Banque & Finances"
        if "juridiq" in low or "droit" in low or "avocat" in low:
            return "Services Juridiques & Droit"
        if "restaur" in low or "gastronom" in low:
            return "Restauration & Gastronomie"
        if "fitness" in low or "sport" in low:
            return "Sport & Fitness"
        if "auto" in low or "garage" in low:
            return "Automobile & Réparation"
        if "boulanger" in low or "alimentaire" in low:
            return "Commerce & Artisanat Alimentaire"
        if "habitud" in low:
            return "Santé, Sport & Habitudes"
        if "prise de note" in low:
            return "Productivité & Prise de Notes"
        if "cyber" in low or "authentifi" in low:
            return "Cybersécurité & Authentification"
        if "web" in low or "digital" in low:
            return "Web & Communication Digitale"
        return raw

    return ARCHETYPE_DEFAULT_DOMAINS.get(task_type, "Système d'Information Général")


def _clean_humaneval_docstring(raw_prompt: str) -> str:
    """Extrait la description naturelle d'un docstring HumanEval sans citations ni doctests >>>."""
    match = re.search(r'(?:"""|\'\'\')(.*?)(?:"""|\'\'\')', raw_prompt, re.S)
    body = match.group(1) if match else raw_prompt
    clean_lines: List[str] = []
    for line in body.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith(">>>"):
            break
        clean_lines.append(stripped)
    text = " ".join(clean_lines).strip()
    return re.sub(r"\s+", " ", text)[:220]


def _load_holdout_keys() -> Set[str]:
    if not HOLDOUT_PATH.exists():
        return set()
    try:
        items = json.loads(HOLDOUT_PATH.read_text(encoding="utf-8"))
        return {_normalize_key(it["prompt"]) for it in items if it.get("prompt")}
    except Exception:
        return set()


def load_all_datasets(
    include_active_samples: bool = True,
    extra_samples: Optional[List[Dict[str, Any]]] = None,
    return_metadata: bool = False,
):
    """Charge, nettoie et déduplique les sources multi-tâches avec `sample_weight` et `core_group`."""
    holdout_keys = _load_holdout_keys()
    records: Dict[str, Dict[str, Any]] = {}

    def _add_record(
        prompt: str,
        task_type: str,
        arch: Optional[str] = None,
        domain: Optional[str] = None,
        capabilities: Optional[List[str]] = None,
        security_tier: Optional[str] = None,
        weight: float = 1.0,
        core_group: Optional[str] = None,
        source: str = "unknown",
    ) -> None:
        text = re.sub(r"\s+", " ", (prompt or "").strip())
        if len(text) < 6:
            return
        norm_key = _normalize_key(text)
        if not norm_key or norm_key in holdout_keys:
            return
        if "cryptic exotic edge case" in norm_key:
            return

        canon_task = task_type.strip().upper()
        canon_arch = arch or ARCH_MAPPING.get(canon_task, "FastAPI_Pydantic_SQLite")
        canon_dom = canonicalize_domain(domain, text, canon_task)
        inferred_caps, inferred_sec = infer_capabilities_and_security(text, canon_task, capabilities)
        eff_sec = security_tier if security_tier in ("high_security_owasp", "standard_owasp") else inferred_sec
        if eff_sec == "high_security_owasp" and "has_auth_security" not in inferred_caps:
            inferred_caps = sorted(set(inferred_caps) | {"has_auth_security"})
        eff_group = core_group or _stem_group_key(text, canon_task)

        existing = records.get(norm_key)
        if existing is None:
            records[norm_key] = {
                "prompt": text,
                "task_type": canon_task,
                "arch": canon_arch,
                "domain": canon_dom,
                "capabilities": inferred_caps,
                "security_tier": eff_sec,
                "weight": float(weight),
                "core_group": eff_group,
                "source": source,
            }
        else:
            # Conserver la priorité la plus élevée sans dupliquer la ligne
            if weight >= existing["weight"]:
                existing["task_type"] = canon_task
                existing["arch"] = canon_arch
                existing["domain"] = canon_dom
                existing["security_tier"] = eff_sec
                existing["weight"] = float(weight)
                existing["core_group"] = eff_group
                existing["source"] = source
            existing["capabilities"] = sorted(set(existing["capabilities"]) | set(inferred_caps))

    print("[*] Étape 1/4 : Chargement et déduplication des datasets d'ingénierie logicielle...")

    # 1. Corpus combinatoire hors-ligne équilibré (weight=1.0)
    if COMPREHENSIVE_OFFLINE_PATH.exists():
        offline_data = json.loads(COMPREHENSIVE_OFFLINE_PATH.read_text(encoding="utf-8"))
        for item in offline_data:
            _add_record(
                prompt=item["prompt"],
                task_type=item.get("task_type", "REST_API_CRUD"),
                arch=item.get("architecture_pattern"),
                domain=item.get("domain"),
                capabilities=item.get("capabilities"),
                security_tier=item.get("security_tier"),
                weight=1.0,
                core_group=item.get("core_group"),
                source=item.get("source", "offline"),
            )
        print(f"  -> {len(offline_data):,} cas hors-ligne diversifiés chargés.")

    # 2. Cas synthétiques Google Gemini API (weight=2.0)
    if GEMINI_CASES_PATH.exists():
        gemini_data = json.loads(GEMINI_CASES_PATH.read_text(encoding="utf-8"))
        for item in gemini_data:
            _add_record(
                prompt=item["prompt"],
                task_type=item.get("task_type", "REST_API_CRUD"),
                arch=item.get("architecture_pattern"),
                domain=item.get("domain"),
                capabilities=item.get("capabilities"),
                security_tier=item.get("security_tier"),
                weight=2.0,
                source=item.get("source", "gemini"),
            )
        print(f"  -> {len(gemini_data)} cas Google Gemini / benchmark chargés.")

    # 3. Échantillons académiques prioritaires (weight=3.0)
    if SAMPLE_PATH.exists():
        sample_data = json.loads(SAMPLE_PATH.read_text(encoding="utf-8"))
        for item in sample_data:
            _add_record(
                prompt=item["prompt"],
                task_type=item.get("task_type", "REST_API_CRUD"),
                arch=item.get("architecture_pattern"),
                domain=item.get("domain"),
                weight=3.0,
                source="academic_sample",
            )
        print(f"  -> {len(sample_data)} prompts académiques prioritaires chargés.")

    # 4. Échantillons d'apprentissage actif nettoyés (weight=4.0)
    if include_active_samples and ACTIVE_SAMPLES_PATH.exists():
        active_data = json.loads(ACTIVE_SAMPLES_PATH.read_text(encoding="utf-8"))
        for item in active_data:
            _add_record(
                prompt=item["prompt"],
                task_type=item.get("task_type", "REST_API_CRUD"),
                arch=item.get("architecture_pattern"),
                domain=item.get("domain"),
                capabilities=item.get("capabilities"),
                security_tier=item.get("security_tier"),
                weight=4.0,
                source="active_learning",
            )
        print(f"  -> {len(active_data)} échantillons d'apprentissage actif chargés.")

    # 4b. Nouveaux échantillons injectés (ex: cycle AutoLearningEngine)
    if extra_samples:
        for item in extra_samples:
            _add_record(
                prompt=item["prompt"],
                task_type=item.get("task_type", "REST_API_CRUD"),
                arch=item.get("architecture_pattern"),
                domain=item.get("domain"),
                capabilities=item.get("capabilities"),
                security_tier=item.get("security_tier"),
                weight=4.0,
                source="active_learning_extra",
            )

    # 5. MBPP (Google Research, weight=0.6)
    mbpp_path = EXTERNAL_DIR / "mbpp_algorithms.jsonl"
    if mbpp_path.exists():
        mbpp_count = 0
        with open(mbpp_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    item = json.loads(line)
                    text = item.get("text", "").strip()
                    if text:
                        _add_record(
                            prompt=text,
                            task_type="ALGO_COMPUTE",
                            arch="Python_Algorithmic_Module",
                            domain="Algorithmes & Calcul Haute Performance",
                            weight=0.6,
                            core_group=f"mbpp:{item.get('task_id', mbpp_count)}",
                            source="mbpp",
                        )
                        mbpp_count += 1
        print(f"  -> {mbpp_count} problèmes algorithmiques chargés depuis MBPP.")

    # 6. HumanEval nettoyé (OpenAI, weight=0.6)
    humaneval_path = EXTERNAL_DIR / "humaneval_algorithms.jsonl"
    if humaneval_path.exists():
        he_count = 0
        with open(humaneval_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    item = json.loads(line)
                    raw = item.get("prompt", "").strip()
                    doc = _clean_humaneval_docstring(raw)
                    if doc and len(doc) >= 12:
                        _add_record(
                            prompt=doc,
                            task_type="ALGO_COMPUTE",
                            arch="Python_Algorithmic_Module",
                            domain="Algorithmes & Calcul Haute Performance",
                            weight=0.6,
                            core_group=f"humaneval:{item.get('task_id', he_count)}",
                            source="humaneval",
                        )
                        he_count += 1
        print(f"  -> {he_count} problèmes algorithmiques nettoyés depuis HumanEval.")

    # 7. Spider : Schémas relationnels (spider_tables_schemas.json) + requêtes SQL filtrées
    spider_schemas_path = EXTERNAL_DIR / "spider_tables_schemas.json"
    if spider_schemas_path.exists():
        schemas = json.loads(spider_schemas_path.read_text(encoding="utf-8"))
        schema_count = 0
        for s in schemas:
            db_id = str(s.get("db_id", "")).strip()
            tables = [str(t) for t in s.get("table_names_original", [])][:6]
            if db_id and tables:
                clean_db = db_id.replace("_", " ")
                tables_str = ", ".join(tables)
                prompt_text = (
                    f"Design a normalized 3NF SQLite relational database schema for {clean_db} "
                    f"with tables {tables_str} and foreign key SQL queries"
                )
                _add_record(
                    prompt=prompt_text,
                    task_type="SQL_RELATIONAL",
                    arch="SQLite_3NF_Relational_Schema",
                    domain="Bases de Données Relationnelles & SQL",
                    capabilities=["has_sqlite_persistence"],
                    weight=0.8,
                    core_group=f"spider_schema:{db_id}",
                    source="spider_schema",
                )
                schema_count += 1
        print(f"  -> {schema_count} schémas relationnels SQL synthétisés depuis Spider tables.json.")

    spider_queries_path = EXTERNAL_DIR / "spider_sql_queries.json"
    if spider_queries_path.exists():
        spider_data = json.loads(spider_queries_path.read_text(encoding="utf-8"))
        filtered_spider = 0
        # Exclure les questions trivia anglaises pures ("How many singers do we have?")
        for item in spider_data:
            q = item.get("question", "").strip()
            q_low = _normalize_key(q)
            if any(k in q_low for k in ["sql", "sqlite", "schema", "3nf", "foreign key", "sql query"]):
                _add_record(
                    prompt=q,
                    task_type="SQL_RELATIONAL",
                    arch="SQLite_3NF_Relational_Schema",
                    domain="Bases de Données Relationnelles & SQL",
                    capabilities=["has_sqlite_persistence"],
                    weight=0.7,
                    core_group=f"spider_q:{item.get('db_id', filtered_spider)}",
                    source="spider_filtered",
                )
                filtered_spider += 1
        print(f"  -> {filtered_spider} requêtes SQL Spider conservées (questions QA brutes filtrées).")

    # 8. User Stories REST (utf-8-sig, weight=0.8)
    hf_path = EXTERNAL_DIR / "endpoints_userstories.csv"
    if hf_path.exists():
        df_hf = pd.read_csv(hf_path, encoding="utf-8-sig")
        ep_count = 0
        for idx, row in df_hf.iterrows():
            story = str(row.get("User Story", "")).strip().strip('"').strip()
            if story and len(story) > 12:
                _add_record(
                    prompt=story,
                    task_type="REST_API_CRUD",
                    arch="FastAPI_Pydantic_SQLite",
                    domain="Système d'Information Général",
                    capabilities=["has_sqlite_persistence"],
                    weight=0.8,
                    core_group=f"userstory:{idx}",
                    source="endpoints_csv",
                )
                ep_count += 1
        print(f"  -> {ep_count} user stories chargées depuis {hf_path.name} (utf-8-sig).")

    # 9. Cas bilingues complémentaires (weight=3.0)
    bilingual_cases = [
        ("Implémenter un algorithme de tri rapide hybride avec seuil d'insertion en Python", "ALGO_COMPUTE", "Algorithmes & Calcul Haute Performance"),
        ("Développer l'algorithme de Dijkstra pour trouver le plus court chemin avec un tas binaire", "ALGO_COMPUTE", "Algorithmes & Calcul Haute Performance"),
        ("Résoudre le problème du sac à dos 0/1 par programmation dynamique avec matrice mémoïsée", "ALGO_COMPUTE", "Algorithmes & Calcul Haute Performance"),
        ("Créer un schéma relationnel SQLite normalisé 3NF pour la gestion des examens avec clés étrangères", "SQL_RELATIONAL", "Bases de Données Relationnelles & SQL"),
        ("Concevoir une base de données relationnelle sqlite avec requêtes pour une librairie", "SQL_RELATIONAL", "Bases de Données Relationnelles & SQL"),
        ("Créer une API REST FastAPI de gestion des étudiants avec notes, filières et relevés", "REST_API_CRUD", "Système d'Information Universitaire"),
        ("Créer une API REST de gestion d animaux pour une clinique vétérinaire", "REST_API_CRUD", "Santé & Soins Médicaux"),
        ("Créer une API de gestion de stock avec alertes", "REST_API_CRUD", "Commerce & Gestion de Stocks"),
        ("API de test", "REST_API_CRUD", "Système d'Information Général"),
        ("Application de suivi des habitudes quotidiennes avec séries et progression", "REST_API_CRUD", "Santé, Sport & Habitudes"),
        ("Créer un site web vitrine avec hero section pour une agence", "WEB_SHOWCASE", "Web & Communication Digitale"),
        ("Landing page moderne pour une startup tech avec formulaire de contact", "WEB_SHOWCASE", "Web & Communication Digitale"),
    ]
    for idx, (p, t, d) in enumerate(bilingual_cases):
        _add_record(
            prompt=p,
            task_type=t,
            domain=d,
            weight=3.0,
            core_group=f"bilingual_core:{t}:{idx}",
            source="bilingual_curated",
        )

    all_rows = list(records.values())
    prompts = [r["prompt"] for r in all_rows]
    task_types = [r["task_type"] for r in all_rows]
    archs = [r["arch"] for r in all_rows]
    domains = [r["domain"] for r in all_rows]
    capabilities = [r["capabilities"] for r in all_rows]
    sample_weights = [r["weight"] for r in all_rows]
    groups = [r["core_group"] for r in all_rows]

    # 10. Corpus de sécurité OWASP bilingue (FNFC latin-1 + prompts logiciels bilingues)
    sec_map: Dict[str, Tuple[str, str, float]] = {}
    fnfc_path = EXTERNAL_DIR / "fnfc_requirements.csv"
    if fnfc_path.exists():
        df_fnfc = pd.read_csv(fnfc_path, encoding="latin-1")
        for _, row in df_fnfc.iterrows():
            text = re.sub(r"\s+", " ", str(row.get("text", "")).strip())
            cls = str(row.get("class", "")).strip()
            if len(text) > 10:
                label = "high_security_owasp" if cls == "SE" else "standard_owasp"
                sec_map[_normalize_key(text)] = (text, label, 0.7)

    for r in all_rows:
        w = 2.5 if r["security_tier"] == "high_security_owasp" else 1.2
        sec_map[_normalize_key(r["prompt"])] = (r["prompt"], r["security_tier"], w)

    sec_prompts = [v[0] for v in sec_map.values()]
    sec_labels = [v[1] for v in sec_map.values()]
    sec_weights = [v[2] for v in sec_map.values()]

    print(f"  -> {len(sec_prompts)} exigences/prompts sécurité bilingues préparés.")
    print(f"  -> {len(prompts):,} exemples UNIQUES prêts (0 fuite holdout).")

    if return_metadata:
        return {
            "prompts": prompts,
            "task_types": task_types,
            "archs": archs,
            "domains": domains,
            "capabilities": capabilities,
            "sample_weight": sample_weights,
            "groups": groups,
            "sec_prompts": sec_prompts,
            "sec_labels": sec_labels,
            "sec_sample_weight": sec_weights,
        }
    return prompts, task_types, archs, sec_prompts, sec_labels


def _cross_validate_grouped(
    pipeline_template: Pipeline,
    fit_step_name: str,
    prompts: List[str],
    labels: List[str],
    groups: List[str],
    sample_weights: List[float],
    n_splits: int = 5,
) -> Tuple[List[float], List[float]]:
    """Exécute une validation croisée groupée sans fuite avec pondération `sample_weight`."""
    X_arr = np.asarray(prompts, dtype=object)
    y_arr = np.asarray(labels, dtype=object)
    g_arr = np.asarray(groups, dtype=object)
    w_arr = np.asarray(sample_weights, dtype=float)

    try:
        splitter = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=42)
        splits = list(splitter.split(X_arr, y_arr, g_arr))
    except Exception:
        splitter = GroupKFold(n_splits=n_splits)
        splits = list(splitter.split(X_arr, y_arr, g_arr))

    fold_accs: List[float] = []
    fold_f1s: List[float] = []
    for train_idx, val_idx in splits:
        model = clone(pipeline_template)
        X_train = X_arr[train_idx].tolist()
        y_train = y_arr[train_idx].tolist()
        w_train = w_arr[train_idx]
        X_val = X_arr[val_idx].tolist()
        y_val = y_arr[val_idx].tolist()

        model.fit(X_train, y_train, **{f"{fit_step_name}__sample_weight": w_train})
        preds = model.predict(X_val)
        fold_accs.append(float(accuracy_score(y_val, preds)))
        fold_f1s.append(float(f1_score(y_val, preds, average="macro", zero_division=0)))

    return fold_accs, fold_f1s


def evaluate_holdout(model: SoftwareClassifierModel, use_analyste: bool = True) -> Dict[str, Any]:
    """Évalue le modèle (et AgentAnalyste end-to-end) sur le jeu isolé holdout_prompts.json."""
    if not HOLDOUT_PATH.exists():
        return {"total": 0, "model_acc": 0.0, "model_f1": 0.0, "analyste_acc": 0.0, "domain_acc": 0.0}

    items = json.loads(HOLDOUT_PATH.read_text(encoding="utf-8"))
    y_true = [it["task_type"] for it in items]
    dom_true = [it["domain"] for it in items]
    sec_true = [it.get("security_tier", "standard_owasp") for it in items]
    cap_true = [set(it.get("capabilities", [])) for it in items]

    model_preds: List[str] = []
    dom_preds: List[str] = []
    sec_preds: List[str] = []
    cap_f1s: List[float] = []

    for it, exp_caps in zip(items, cap_true):
        res = model.predict(it["prompt"])
        model_preds.append(res["predicted_task_type"])
        dom_preds.append(res["predicted_domain"])
        sec_preds.append(res["security_tier"])
        pred_caps = set(res.get("predicted_capabilities", []))
        if not exp_caps and not pred_caps:
            cap_f1s.append(1.0)
        elif not exp_caps or not pred_caps:
            cap_f1s.append(0.0)
        else:
            inter = len(exp_caps & pred_caps)
            cap_f1s.append((2.0 * inter) / (len(exp_caps) + len(pred_caps)))

    model_acc = float(accuracy_score(y_true, model_preds))
    model_f1 = float(f1_score(y_true, model_preds, average="macro", zero_division=0))
    dom_acc = float(accuracy_score(dom_true, dom_preds))
    sec_acc = float(accuracy_score(sec_true, sec_preds))
    cap_f1 = float(np.mean(cap_f1s)) if cap_f1s else 0.0

    analyste_acc = model_acc
    analyste_errors: List[str] = []
    if use_analyste:
        from models.agents.analyste import AgentAnalyste
        from models.nlp_engine import TASK_TYPE_TO_PROJ_TYPE

        rev_map = {v: k for k, v in TASK_TYPE_TO_PROJ_TYPE.items()}
        rev_map["carousel"] = "PHOTO_CAROUSEL"
        analyste = AgentAnalyste()
        analyste.model = model
        a_preds: List[str] = []
        for it in items:
            st = analyste.execute({"user_prompt": it["prompt"], "project_name": "", "history": [], "errors": []})
            tp = st.get("cadrage", {}).get("type_projet", "api")
            pred_arch_type = rev_map.get(tp, "REST_API_CRUD")
            a_preds.append(pred_arch_type)
            if pred_arch_type != it["task_type"]:
                analyste_errors.append(f"'{it['prompt'][:48]}...' exp={it['task_type']} got={pred_arch_type}")
        analyste_acc = float(accuracy_score(y_true, a_preds))

    return {
        "total": len(items),
        "model_acc": model_acc,
        "model_f1": model_f1,
        "analyste_acc": analyste_acc,
        "domain_acc": dom_acc,
        "security_acc": sec_acc,
        "capability_f1": cap_f1,
        "analyste_errors": analyste_errors,
    }


def evaluate_and_retrain_loop():
    """Boucle d'optimisation sans fuite avec CV groupée, entraînement 4-têtes et validation holdout."""
    print("\n" + "=" * 78)
    print(" 🚀 ENTRAÎNEMENT LEAK-FREE & OPTIMISATION MULTI-TÊTES DU MODÈLE IA PROPRE")
    print("=" * 78)

    data = load_all_datasets(include_active_samples=True, return_metadata=True)
    prompts = data["prompts"]
    task_types = data["task_types"]
    archs = data["archs"]
    domains = data["domains"]
    capabilities = data["capabilities"]
    sample_weights = data["sample_weight"]
    groups = data["groups"]
    sec_prompts = data["sec_prompts"]
    sec_labels = data["sec_labels"]
    sec_weights = data["sec_sample_weight"]

    print(f"\n[*] Volume dédupliqué : {len(prompts):,} requêtes uniques | Groupes de racines : {len(set(groups)):,}")
    df_dist = Counter(task_types)
    print("[*] Répartition des 12 archétypes :")
    for cls_name, count in sorted(df_dist.items()):
        print(f"    - {cls_name:<24} : {count:>5} exemples ({count/len(task_types)*100:>5.1f} %)")

    print("\n" + "-" * 78)
    print("[*] Étape 2/4 : Validation Croisée Groupée StratifiedGroupKFold(5) (Zéro Fuite)")
    print("-" * 78)

    from sklearn.linear_model import LogisticRegression

    candidates = [
        {
            "name": "Candidat 1 [Baseline]: Word(1,2) + Char(3,4) + LogisticRegression (C=2.0)",
            "pipeline": Pipeline([
                ("features", _build_hybrid_feature_extractor(word_ngram=(1, 2), char_ngram=(3, 4), max_features=15000, min_df=2)),
                ("clf", LogisticRegression(random_state=42, max_iter=600, C=2.0, class_weight="balanced")),
            ]),
            "fit_step": "clf",
            "c_param": 2.0,
            "ngram": (1, 2),
            "max_features": 15000,
            "sublinear_tf": True,
        },
        {
            "name": "Candidat 2 [Ensemble Calibré]: Word(1,3) + Char(3,5) + Voting(LR + CalibratedLinearSVC + ComplementNB)",
            "pipeline": Pipeline([
                ("features", _build_hybrid_feature_extractor(word_ngram=(1, 3), char_ngram=(3, 5), max_features=25000, min_df=2)),
                ("ensemble", _build_calibrated_ensemble(c_param=3.0, svc_cv=3)),
            ]),
            "fit_step": "ensemble",
            "c_param": 3.0,
            "ngram": (1, 3),
            "max_features": 25000,
            "sublinear_tf": True,
        },
    ]

    leaderboard = []
    for idx, cand in enumerate(candidates, 1):
        print(f"\n[Itération {idx}/{len(candidates)}] Évaluation : {cand['name']}")
        start_t = time.time()
        scores_acc, scores_f1 = _cross_validate_grouped(
            cand["pipeline"],
            cand["fit_step"],
            prompts,
            task_types,
            groups,
            sample_weights,
            n_splits=5,
        )
        elapsed = time.time() - start_t
        mean_acc = float(np.mean(scores_acc) * 100.0)
        std_acc = float(np.std(scores_acc) * 100.0)
        mean_f1 = float(np.mean(scores_f1) * 100.0)

        print(f"  ├─ Folds Accuracy : [{', '.join(f'{s*100:.1f}%' for s in scores_acc)}]")
        print(f"  ├─ Moyenne Accuracy : {mean_acc:.2f}% (±{std_acc:.2f}%)")
        print(f"  ├─ Macro-F1 Score   : {mean_f1:.2f}%")
        print(f"  └─ Temps d'exécution : {elapsed:.2f}s")

        leaderboard.append({
            "cand": cand,
            "mean_acc": mean_acc,
            "mean_f1": mean_f1,
            "std_acc": std_acc,
        })

    best = max(leaderboard, key=lambda x: x["mean_f1"])
    print("\n" + "=" * 78)
    print(f" 🏆 CHAMPION SÉLECTIONNÉ : {best['cand']['name']}")
    print(f"    Macro-F1 StratifiedGroupKFold(5) : {best['mean_f1']:.2f}% | Exactitude : {best['mean_acc']:.2f}%")
    print("=" * 78)

    print("\n[*] Étape 3/4 : Entraînement final 4-têtes & sérialisation...")
    champion_model = SoftwareClassifierModel(
        ngram_range=best["cand"]["ngram"],
        sublinear_tf=best["cand"]["sublinear_tf"],
        c_param=best["cand"]["c_param"],
        max_features=best["cand"]["max_features"],
        min_df=2,
    )
    champion_model.fit(
        prompts=prompts,
        task_types=task_types,
        archs=archs,
        sec_prompts=sec_prompts,
        sec_labels=sec_labels,
        domains=domains,
        capabilities=capabilities,
        sample_weight=sample_weights,
        sec_sample_weight=sec_weights,
    )

    train_preds = champion_model.task_pipeline.predict(prompts)
    print("\n[+] Rapport de classification sur le corpus dédupliqué :\n", flush=True)
    print(classification_report(task_types, train_preds, digits=4))

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(champion_model, MODEL_PATH)
    print(f"[✓] Modèle 4-têtes sauvegardé dans : {MODEL_PATH}")

    print("\n" + "-" * 78)
    print(" 🧪 Étape 4/4 : ÉVALUATION HORS-ÉCHANTILLON (data/eval/holdout_prompts.json)")
    print("-" * 78)
    holdout_metrics = evaluate_holdout(champion_model, use_analyste=True)
    print(f"  • Prompts évalués (0 overlap)  : {holdout_metrics['total']}")
    print(f"  • Exactitude ML Head 1 (Task)  : {holdout_metrics['model_acc']*100:.2f}% (Macro-F1: {holdout_metrics['model_f1']*100:.2f}%)")
    print(f"  • Exactitude AgentAnalyste E2E : {holdout_metrics['analyste_acc']*100:.2f}%")
    print(f"  • Exactitude Head 2 (Domaines) : {holdout_metrics['domain_acc']*100:.2f}%")
    print(f"  • Macro-F1 Head 3a (Capacités) : {holdout_metrics['capability_f1']*100:.2f}%")
    print(f"  • Exactitude Head 3b (OWASP)   : {holdout_metrics['security_acc']*100:.2f}%")
    if holdout_metrics.get("analyste_errors"):
        print(f"  • Écarts restants ({len(holdout_metrics['analyste_errors'])}) :")
        for err in holdout_metrics["analyste_errors"][:10]:
            print(f"      - {err}")
    print("=" * 78)

    try:
        import mlflow

        mlruns_dir = (BASE_DIR / "mlruns").resolve()
        mlflow.set_tracking_uri(mlruns_dir.as_uri())
        mlflow.set_experiment("multiagent-software-factory")
        with mlflow.start_run(run_name=best["cand"]["name"]):
            mlflow.log_params({
                "champion_name": best["cand"]["name"],
                "ngram_range": str(best["cand"]["ngram"]),
                "sublinear_tf": best["cand"]["sublinear_tf"],
                "c_param": best["cand"]["c_param"],
                "max_features": best["cand"]["max_features"],
                "num_samples": len(prompts),
            })
            mlflow.log_metrics({
                "cv_macro_f1": best["mean_f1"],
                "cv_accuracy": best["mean_acc"],
                "holdout_model_acc": holdout_metrics["model_acc"],
                "holdout_model_f1": holdout_metrics["model_f1"],
                "holdout_analyste_acc": holdout_metrics["analyste_acc"],
                "holdout_domain_acc": holdout_metrics["domain_acc"],
                "holdout_capability_f1": holdout_metrics["capability_f1"],
                "holdout_security_acc": holdout_metrics["security_acc"],
            })
            mlflow.log_artifact(str(MODEL_PATH), artifact_path="model")
        print(f"[✓] Run MLflow enregistré dans : {mlruns_dir}")
    except ImportError:
        print("[!] MLflow non installé — suivi d'expérience ignoré.")

    return champion_model


def train_and_save():
    """Alias rétrocompatible requis par tests/test_model.py."""
    return evaluate_and_retrain_loop()


if __name__ == "__main__":
    evaluate_and_retrain_loop()
