"""Script d'acquisition et de préparation des datasets externes pour le Studio Python & SQL.
Télécharge et formate automatiquement :
1. MBPP (Google Research) : ~1 000 problèmes algorithmiques Python avec tests assert.
2. HumanEval (OpenAI) : 164 défis algorithmiques avec solutions canoniques.
3. Spider (Yale / Hugging Face) : 166 schémas relationnels SQLite et 1 034 requêtes SQL annotées.
"""
from __future__ import annotations

import gzip
import io
import json
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
EXTERNAL_DIR = BASE_DIR / "data" / "external"
EXTERNAL_DIR.mkdir(parents=True, exist_ok=True)


def download_mbpp() -> Path:
    """Télécharge le dataset MBPP (Mostly Basic Python Problems) depuis Google Research."""
    url = "https://raw.githubusercontent.com/google-research/google-research/master/mbpp/mbpp.jsonl"
    dest = EXTERNAL_DIR / "mbpp_algorithms.jsonl"
    print(f"[1/3] Téléchargement MBPP depuis {url}...")
    req = urllib.request.Request(url, headers={"User-Agent": "MultiagentSoftwareStudio/1.0"})
    with urllib.request.urlopen(req, timeout=30) as response, open(dest, "wb") as out_file:
        out_file.write(response.read())
    
    # Validation du nombre de lignes
    with open(dest, "r", encoding="utf-8") as f:
        count = sum(1 for line in f if line.strip())
    print(f"  -> MBPP enregistré avec succès : {count} problèmes dans {dest.name}")
    return dest


def download_humaneval() -> Path:
    """Télécharge le dataset HumanEval depuis OpenAI."""
    url = "https://raw.githubusercontent.com/openai/human-eval/master/data/HumanEval.jsonl.gz"
    dest = EXTERNAL_DIR / "humaneval_algorithms.jsonl"
    print(f"[2/3] Téléchargement HumanEval depuis {url}...")
    req = urllib.request.Request(url, headers={"User-Agent": "MultiagentSoftwareStudio/1.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        compressed_bytes = response.read()
    
    with gzip.GzipFile(fileobj=io.BytesIO(compressed_bytes)) as gz_file, open(dest, "wb") as out_file:
        out_file.write(gz_file.read())

    with open(dest, "r", encoding="utf-8") as f:
        count = sum(1 for line in f if line.strip())
    print(f"  -> HumanEval enregistré avec succès : {count} problèmes dans {dest.name}")
    return dest


def download_spider_schemas() -> Path:
    """Télécharge les schémas relationnels et requêtes du benchmark Spider."""
    tables_url = "https://raw.githubusercontent.com/taoyds/spider/master/evaluation_examples/examples/tables.json"
    queries_url = "https://raw.githubusercontent.com/taoyds/spider/master/evaluation_examples/examples/dev.json"
    dest_tables = EXTERNAL_DIR / "spider_tables_schemas.json"
    dest_queries = EXTERNAL_DIR / "spider_sql_queries.json"
    
    print(f"[3/3] Téléchargement des schémas et requêtes relationnels Spider...")
    req_tables = urllib.request.Request(tables_url, headers={"User-Agent": "MultiagentSoftwareStudio/1.0"})
    with urllib.request.urlopen(req_tables, timeout=30) as response, open(dest_tables, "wb") as out_file:
        out_file.write(response.read())

    req_queries = urllib.request.Request(queries_url, headers={"User-Agent": "MultiagentSoftwareStudio/1.0"})
    with urllib.request.urlopen(req_queries, timeout=30) as response, open(dest_queries, "wb") as out_file:
        out_file.write(response.read())

    with open(dest_tables, "r", encoding="utf-8") as f:
        tables_count = len(json.load(f))
    with open(dest_queries, "r", encoding="utf-8") as f:
        queries_count = len(json.load(f))

    print(f"  -> Spider enregistré : {tables_count} bases SQLite relationnelles et {queries_count} requêtes SQL annotées.")
    return dest_tables


if __name__ == "__main__":
    print("=" * 60)
    print("Acquisition des Datasets d'Ingénierie Logicielle Python & SQL")
    print("=" * 60)
    download_mbpp()
    download_humaneval()
    download_spider_schemas()
    print("=" * 60)
    print("Tous les datasets externes sont prêts dans data/external/ !")

