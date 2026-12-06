"""Tests unitaires et d'intégration pour l'Agent Sécurité (Étape 4 - Sécurité).

Valide :
1. L'analyse statique AST pour la détection des vulnérabilités d'injection SQL :
   - F-strings dans cursor.execute() (direct ou via variable)
   - Formatage modulo % dans cursor.execute() (direct ou via variable)
   - Méthode .format() dans cursor.execute() (direct ou via variable)
   - Concaténation binaire + dans cursor.execute() (direct ou via variable)
2. La validation des requêtes paramétrées avec placeholders ('?' avec tuple ou liste).
3. La conformité du typage statique (annotations de type sur paramètres et retours).
4. La détection des secrets codés en dur et des modèles Pydantic.
5. L'exécution globale de l'Agent Sécurité sur un ProjectState complet.
"""
from __future__ import annotations

import sys
import types
import pytest

# Prévention des erreurs de syntaxe transitoires dans d'autres agents concurrents
if "models.agents.analyste" not in sys.modules:
    try:
        import models.agents.analyste  # type: ignore
    except Exception:
        _mock_analyste = types.ModuleType("models.agents.analyste")
        _mock_analyste.AgentAnalyste = type("AgentAnalyste", (), {})  # type: ignore
        sys.modules["models.agents.analyste"] = _mock_analyste

from models.agents.securite import AgentSecurite, SQLInjectionVisitor, TypingComplianceVisitor
from models.state import ProjectState


@pytest.fixture
def security_agent() -> AgentSecurite:
    """Fournit une instance fraîche de l'Agent Sécurité pour chaque test."""
    return AgentSecurite()


# ============================================================================
# 1. Tests d'injection SQL : F-strings
# ============================================================================

def test_sql_injection_fstring_direct(security_agent: AgentSecurite) -> None:
    """Détecte l'usage direct d'une f-string dans cursor.execute()."""
    code = """
import sqlite3

def get_user(user_id: int):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")
    return cursor.fetchone()
"""
    vulns = security_agent.check_sql_injection(code)
    assert len(vulns) >= 1
    assert any("f-string" in v.lower() for v in vulns)


def test_sql_injection_fstring_variable(security_agent: AgentSecurite) -> None:
    """Détecte une f-string assignée à une variable puis passée à cursor.execute()."""
    code = """
def delete_item(item_name: str, cursor):
    query = f"DELETE FROM catalog WHERE name = '{item_name}'"
    cursor.execute(query)
"""
    vulns = security_agent.check_sql_injection(code)
    assert len(vulns) >= 1
    assert any("f-string" in v.lower() and "query" in v for v in vulns)


# ============================================================================
# 2. Tests d'injection SQL : Formatage modulo %
# ============================================================================

def test_sql_injection_percent_formatting_direct(security_agent: AgentSecurite) -> None:
    """Détecte le formatage modulo % direct dans cursor.execute()."""
    code = """
def search_items(keyword: str, cursor):
    cursor.execute("SELECT * FROM items WHERE title LIKE '%%%s%%'" % keyword)
    return cursor.fetchall()
"""
    vulns = security_agent.check_sql_injection(code)
    assert len(vulns) >= 1
    assert any("modulo (%)" in v or "%" in v for v in vulns)


def test_sql_injection_percent_formatting_variable(security_agent: AgentSecurite) -> None:
    """Détecte le formatage modulo % via une variable."""
    code = """
def update_role(username: str, role: str, cursor):
    sql = "UPDATE accounts SET role = '%s' WHERE username = '%s'" % (role, username)
    cursor.execute(sql)
"""
    vulns = security_agent.check_sql_injection(code)
    assert len(vulns) >= 1
    assert any("modulo" in v.lower() for v in vulns)


# ============================================================================
# 3. Tests d'injection SQL : Méthode .format()
# ============================================================================

def test_sql_injection_str_format_direct(security_agent: AgentSecurite) -> None:
    """Détecte l'appel .format() directement dans cursor.execute()."""
    code = """
def get_records(table: str, cursor):
    cursor.execute("SELECT * FROM {}".format(table))
    return cursor.fetchall()
"""
    vulns = security_agent.check_sql_injection(code)
    assert len(vulns) >= 1
    assert any(".format()" in v for v in vulns)


def test_sql_injection_str_format_variable(security_agent: AgentSecurite) -> None:
    """Détecte l'appel .format() stocké dans une variable."""
    code = """
def find_by_email(email: str, cursor):
    query = "SELECT id, email FROM users WHERE email = '{0}'".format(email)
    cursor.execute(query)
"""
    vulns = security_agent.check_sql_injection(code)
    assert len(vulns) >= 1
    assert any(".format()" in v for v in vulns)


# ============================================================================
# 4. Tests d'injection SQL : Concaténation binaire (+)
# ============================================================================

def test_sql_injection_binary_concatenation_direct(security_agent: AgentSecurite) -> None:
    """Détecte la concaténation de chaînes avec l'opérateur binaire + dans execute()."""
    code = """
def filter_by_category(category_name: str, cursor):
    cursor.execute("SELECT * FROM products WHERE category = '" + category_name + "'")
    return cursor.fetchall()
"""
    vulns = security_agent.check_sql_injection(code)
    assert len(vulns) >= 1
    assert any("concaténation binaire (+)" in v for v in vulns)


def test_sql_injection_binary_concatenation_variable(security_agent: AgentSecurite) -> None:
    """Détecte la concaténation binaire (+) via une variable intermédiaire."""
    code = """
def get_user_by_id(uid: str, cursor):
    statement = "SELECT * FROM users WHERE id = " + str(uid)
    cursor.execute(statement)
"""
    vulns = security_agent.check_sql_injection(code)
    assert len(vulns) >= 1
    assert any("concaténation binaire (+)" in v for v in vulns)


def test_sql_injection_augmented_assignment(security_agent: AgentSecurite) -> None:
    """Détecte la construction de requête par assignation augmentée (query += ...)."""
    code = """
def dynamic_search(term: str, cursor):
    sql = "SELECT * FROM items WHERE 1=1"
    sql += " AND name = '" + term + "'"
    cursor.execute(sql)
"""
    vulns = security_agent.check_sql_injection(code)
    assert len(vulns) >= 1
    assert any("concaténation" in v.lower() or "+=" in v for v in vulns)


# ============================================================================
# 5. Tests des requêtes sécurisées et paramétrées ('?' avec tuple/liste)
# ============================================================================

def test_parameterized_query_with_tuple_passes_cleanly(security_agent: AgentSecurite) -> None:
    """Vérifie qu'une requête paramétrée avec placeholder '?' et un tuple passe sans vulnérabilité."""
    code = """
def get_user_by_id(user_id: int, cursor):
    cursor.execute("SELECT id, username, email FROM users WHERE id = ?", (user_id,))
    return cursor.fetchone()
"""
    is_clean, queries = security_agent.verify_parameterized_queries(code)
    assert is_clean is True
    assert len(queries) == 1
    assert len(security_agent.check_sql_injection(code)) == 0


def test_parameterized_query_with_list_passes_cleanly(security_agent: AgentSecurite) -> None:
    """Vérifie qu'une requête paramétrée avec placeholder '?' et une liste passe sans vulnérabilité."""
    code = """
def filter_items(category: str, min_price: float, cursor):
    cursor.execute(
        "SELECT * FROM items WHERE category = ? AND price >= ?",
        [category, min_price]
    )
    return cursor.fetchall()
"""
    is_clean, queries = security_agent.verify_parameterized_queries(code)
    assert is_clean is True
    assert len(queries) == 1
    assert len(security_agent.check_sql_injection(code)) == 0


def test_parameterized_insert_query_passes_cleanly(security_agent: AgentSecurite) -> None:
    """Vérifie qu'un INSERT avec multiples placeholders '?' et un tuple passe sans alerte."""
    code = """
def create_customer(name: str, email: str, age: int, cursor):
    cursor.execute(
        "INSERT INTO customers (name, email, age) VALUES (?, ?, ?)",
        (name, email, age)
    )
"""
    is_clean, queries = security_agent.verify_parameterized_queries(code)
    assert is_clean is True
    assert len(queries) == 1
    assert len(security_agent.check_sql_injection(code)) == 0


def test_parameterized_query_via_constant_variable(security_agent: AgentSecurite) -> None:
    """Vérifie qu'une constante SQL déclarée dans une variable et exécutée avec paramètres passe cleanly."""
    code = """
SELECT_QUERY = "SELECT * FROM orders WHERE status = ? AND total > ?"

def fetch_orders(status: str, min_total: float, cursor):
    cursor.execute(SELECT_QUERY, (status, min_total))
    return cursor.fetchall()
"""
    is_clean, queries = security_agent.verify_parameterized_queries(code)
    assert is_clean is True
    assert len(queries) == 1
    assert len(security_agent.check_sql_injection(code)) == 0


def test_static_constant_query_passes_cleanly(security_agent: AgentSecurite) -> None:
    """Vérifie qu'une requête SQL statique sans paramètres (ex: lecture de catalogue) passe sans alerte."""
    code = """
def list_all_active_users(cursor):
    cursor.execute("SELECT id, username FROM users WHERE is_active = 1")
    return cursor.fetchall()
"""
    is_clean, queries = security_agent.verify_parameterized_queries(code)
    assert is_clean is True
    assert len(security_agent.check_sql_injection(code)) == 0


# ============================================================================
# 6. Tests des cas hybrides et pièges
# ============================================================================

def test_hybrid_query_fstring_and_placeholder_flagged(security_agent: AgentSecurite) -> None:
    """Détecte une vulnérabilité si une f-string est utilisée même avec des paramètres '?'."""
    code = """
def get_records(table_name: str, item_id: int, cursor):
    # F-string sur le nom de table + placeholder pour la valeur -> RESTE VULNERABLE !
    cursor.execute(f"SELECT * FROM {table_name} WHERE id = ?", (item_id,))
"""
    vulns = security_agent.check_sql_injection(code)
    assert len(vulns) >= 1
    assert any("f-string" in v for v in vulns)


def test_hybrid_query_binary_add_and_placeholder_flagged(security_agent: AgentSecurite) -> None:
    """Détecte une vulnérabilité si la concaténation (+) est utilisée avec des paramètres '?'."""
    code = """
def query_table(prefix: str, identifier: int, cursor):
    cursor.execute("SELECT * FROM " + prefix + "_data WHERE id = ?", (identifier,))
"""
    vulns = security_agent.check_sql_injection(code)
    assert len(vulns) >= 1
    assert any("concaténation binaire (+)" in v for v in vulns)


def test_placeholder_without_parameters_flagged(security_agent: AgentSecurite) -> None:
    """Alerte si un placeholder '?' est présent mais qu'aucun tuple/liste de paramètres n'est fourni."""
    code = """
def broken_query(cursor):
    cursor.execute("SELECT * FROM accounts WHERE id = ?")
"""
    vulns = security_agent.check_sql_injection(code)
    assert len(vulns) >= 1
    assert any("sans paramètres fournis" in v for v in vulns)


# ============================================================================
# 7. Tests de conformité du typage statique (PEP 484)
# ============================================================================

def test_typing_compliance_fully_typed_code(security_agent: AgentSecurite) -> None:
    """Valide qu'un code entièrement typé respecte la conformité PEP 484."""
    code = """
from typing import List, Optional

def calculate_discount(price: float, discount_rate: float) -> float:
    return price * (1.0 - discount_rate)

async def fetch_user_roles(user_id: int) -> List[str]:
    return ["user", "admin"]
"""
    result = security_agent.check_typing_compliance(code, strict=True)
    assert result["is_compliant"] is True
    assert len(result["issues"]) == 0
    assert result["typed_parameters"] == 3
    assert result["total_parameters"] == 3


def test_typing_compliance_missing_parameter_type(security_agent: AgentSecurite) -> None:
    """Détecte l'absence d'annotation de type sur les paramètres de fonction."""
    code = """
def process_data(data, format_type: str):
    return len(data)
"""
    result = security_agent.check_typing_compliance(code, strict=False)
    assert result["is_compliant"] is False
    assert len(result["issues"]) == 1
    assert "data" in result["issues"][0]


def test_typing_compliance_strict_mode_missing_return(security_agent: AgentSecurite) -> None:
    """Détecte l'absence d'annotation de retour en mode strict."""
    code = """
def add_numbers(a: int, b: int):
    return a + b
"""
    result = security_agent.check_typing_compliance(code, strict=True)
    assert result["is_compliant"] is False
    assert any("Annotation de retour obligatoire" in issue for issue in result["issues"])


# ============================================================================
# 8. Tests des secrets codés en dur et validation Pydantic
# ============================================================================

def test_hardcoded_secrets_detected(security_agent: AgentSecurite) -> None:
    """Détecte une clé d'API ou un mot de passe écrit en clair dans le code."""
    code = """
api_key = "sk_live_secret_token_123456789"
db_password = "SuperAdminPassword2026!"
"""
    vulns = security_agent.check_hardcoded_secrets(code)
    assert len(vulns) >= 1


def test_clean_environment_variable_passes(security_agent: AgentSecurite) -> None:
    """Vérifie que l'utilisation de os.getenv() ne déclenche pas d'alerte de secret."""
    code = """
import os

api_key = os.getenv("API_KEY")
db_password = os.getenv("DB_PASSWORD", "default_for_test")
"""
    vulns = security_agent.check_hardcoded_secrets(code)
    assert len(vulns) == 0


def test_fastapi_missing_pydantic_detected(security_agent: AgentSecurite) -> None:
    """Alerte si une route FastAPI d'écriture n'utilise pas BaseModel."""
    code = """
from fastapi import FastAPI
app = FastAPI()

@app.post("/items")
def create_item(payload: dict):
    return payload
"""
    vulns = security_agent.check_pydantic_validation(code)
    assert len(vulns) >= 1
    assert any("Pydantic" in v for v in vulns)


# ============================================================================
# 9. Test d'exécution globale de l'Agent Sécurité (execute)
# ============================================================================

def test_execute_with_secure_project_state(security_agent: AgentSecurite) -> None:
    """Vérifie qu'un code sécurisé est approuvé (score 100, stage interface)."""
    secure_main_py = """
from fastapi import FastAPI
from pydantic import BaseModel
import sqlite3

app = FastAPI()

class ItemCreate(BaseModel):
    name: str
    price: float

@app.post("/items", response_model=ItemCreate)
def create_item(item: ItemCreate) -> ItemCreate:
    conn = sqlite3.connect("app.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO items (name, price) VALUES (?, ?)", (item.name, item.price))
    conn.commit()
    return item
"""
    state: ProjectState = {
        "project_id": "proj_secure_001",
        "stage": "securite",
        "api_code": {"main.py": secure_main_py},
        "history": [],
        "errors": [],
    }

    result_state = security_agent.execute(state)
    audit = result_state["security_audit"]

    assert audit["is_secure"] is True
    assert audit["status"] == "APPROVED"
    assert audit["owasp_score"] == 100
    assert audit["sql_injection_detected"] is False
    assert audit["parameterized_queries_count"] >= 1
    assert result_state["stage"] == "interface"


def test_execute_with_vulnerable_project_state(security_agent: AgentSecurite) -> None:
    """Vérifie qu'un code vulnérable est rejeté (status REJECTED, stage inchangé)."""
    vulnerable_main_py = """
import sqlite3

def find_user(username: str):
    conn = sqlite3.connect("app.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE name = '" + username + "'")
    return cursor.fetchall()
"""
    state: ProjectState = {
        "project_id": "proj_vuln_002",
        "stage": "securite",
        "api_code": {"main.py": vulnerable_main_py},
        "history": [],
        "errors": [],
    }

    result_state = security_agent.execute(state)
    audit = result_state["security_audit"]

    assert audit["is_secure"] is False
    assert audit["status"] == "REJECTED"
    assert audit["owasp_score"] < 100
    assert audit["sql_injection_detected"] is True
    assert len(audit["vulnerabilities"]) >= 1
    # Le stage ne doit pas avancer vers 'interface' en cas de rejet
    assert result_state["stage"] == "securite"
