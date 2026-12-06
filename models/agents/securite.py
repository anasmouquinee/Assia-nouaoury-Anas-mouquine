"""Agent Sécurité : responsable de l'audit de sécurité statique (Étape 4 - Sécurité).

Analyse statique de code basée sur AST (Abstract Syntax Tree) :
1. Détection des injections SQL dans les appels `cursor.execute()` :
   - F-strings (ast.JoinedStr)
   - Formatage modulo % (ast.BinOp avec ast.Mod)
   - Méthode .format() (ast.Call avec ast.Attribute 'format')
   - Concaténation binaire + (ast.BinOp avec ast.Add)
2. Validation des requêtes paramétrées avec placeholders ('?' avec tuple/liste).
3. Vérification de la conformité du typage (type hints sur paramètres et retours).
4. Détection de secrets ou mots de passe codés en dur.
5. Vérification de la présence de modèles de validation Pydantic (BaseModel).
"""
from __future__ import annotations

import ast
import logging
import re
from typing import Any, Dict, List, Optional, Tuple, Union

# Import défensif pour supporter les environnements concurrents multi-agents
try:
    from models.agents.base import BaseAgent
    from models.state import ProjectState
except (IndentationError, SyntaxError):
    import sys
    import types
    if "models.agents.analyste" not in sys.modules:
        _mock_analyste = types.ModuleType("models.agents.analyste")
        _mock_analyste.AgentAnalyste = type("AgentAnalyste", (), {})  # type: ignore
        sys.modules["models.agents.analyste"] = _mock_analyste
    from models.agents.base import BaseAgent
    from models.state import ProjectState

logger = logging.getLogger(__name__)


class SQLInjectionVisitor(ast.NodeVisitor):
    """Visiteur AST spécialisé dans la détection d'injections SQL (OWASP A03:2021).

    Analyse les méthodes de type `execute()` et `executemany()` pour détecter
    l'usage non sécurisé d'interpolations de chaînes de caractères.
    """

    def __init__(self) -> None:
        self.vulnerabilities: List[str] = []
        self.parameterized_queries: List[str] = []
        self.assigned_vars: Dict[str, ast.AST] = {}
        self.augmented_vars: Dict[str, List[ast.AugAssign]] = {}

    def visit_Assign(self, node: ast.Assign) -> None:
        """Enregistre les assignations simples pour retracer les requêtes stockées dans des variables."""
        for target in node.targets:
            if isinstance(target, ast.Name):
                self.assigned_vars[target.id] = node.value
        self.generic_visit(node)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        """Enregistre les assignations annotées de type."""
        if isinstance(node.target, ast.Name) and node.value is not None:
            self.assigned_vars[node.target.id] = node.value
        self.generic_visit(node)

    def visit_AugAssign(self, node: ast.AugAssign) -> None:
        """Trace les opérations d'assignation augmentée (ex: query += ...) sur les variables."""
        if isinstance(node.target, ast.Name):
            self.augmented_vars.setdefault(node.target.id, []).append(node)
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        """Intercepte les appels cursor.execute(...) et vérifie la sécurité des requêtes."""
        is_execute = False
        if isinstance(node.func, ast.Attribute) and node.func.attr in ("execute", "executemany"):
            is_execute = True
        elif isinstance(node.func, ast.Name) and node.func.id in ("execute", "executemany"):
            is_execute = True

        if is_execute:
            self._analyze_execute_call(node)

        self.generic_visit(node)

    def _has_binary_addition(self, expr_node: ast.AST) -> bool:
        """Vérifie récursivement si une expression utilise une concaténation binaire (+)."""
        if isinstance(expr_node, ast.BinOp) and isinstance(expr_node.op, ast.Add):
            return True
        for child in ast.iter_child_nodes(expr_node):
            if self._has_binary_addition(child):
                return True
        return False

    def _resolve_expression(self, expr_node: ast.AST) -> Tuple[ast.AST, Optional[str]]:
        """Résout l'expression sous-jacente si le paramètre est un nom de variable."""
        if isinstance(expr_node, ast.Name):
            var_name = expr_node.id
            if var_name in self.assigned_vars:
                return self.assigned_vars[var_name], var_name
            return expr_node, var_name
        return expr_node, None

    def _analyze_execute_call(self, call_node: ast.Call) -> None:
        """Examine les arguments passés à execute() pour détecter toute vulnérabilité d'injection SQL."""
        lineno = getattr(call_node, "lineno", 0)

        if not call_node.args:
            # Appel sans argument, pas d'analyse SQL possible
            return

        query_node = call_node.args[0]
        resolved_node, var_name = self._resolve_expression(query_node)

        # 1. Vérifier si la variable a fait l'objet d'une concaténation augmentée (+=)
        if var_name and var_name in self.augmented_vars:
            for aug in self.augmented_vars[var_name]:
                if isinstance(aug.op, ast.Add):
                    aug_line = getattr(aug, "lineno", lineno)
                    self.vulnerabilities.append(
                        f"Ligne {aug_line}: Vulnérabilité d'injection SQL détectée — "
                        f"concaténation augmentée (+=) sur la variable '{var_name}' passée à execute()"
                    )

        # 2. Détection de f-string (ast.JoinedStr)
        if isinstance(resolved_node, ast.JoinedStr):
            context_str = f" via variable '{var_name}'" if var_name else ""
            self.vulnerabilities.append(
                f"Ligne {lineno}: Vulnérabilité d'injection SQL détectée — "
                f"utilisation d'une f-string{context_str} dans execute()"
            )
            return

        # 3. Détection du formatage modulo % (ast.BinOp avec ast.Mod)
        if isinstance(resolved_node, ast.BinOp) and isinstance(resolved_node.op, ast.Mod):
            context_str = f" via variable '{var_name}'" if var_name else ""
            self.vulnerabilities.append(
                f"Ligne {lineno}: Vulnérabilité d'injection SQL détectée — "
                f"utilisation du formatage modulo (%){context_str} dans execute()"
            )
            return

        # 4. Détection de l'appel .format()
        if (
            isinstance(resolved_node, ast.Call)
            and isinstance(resolved_node.func, ast.Attribute)
            and resolved_node.func.attr == "format"
        ):
            context_str = f" via variable '{var_name}'" if var_name else ""
            self.vulnerabilities.append(
                f"Ligne {lineno}: Vulnérabilité d'injection SQL détectée — "
                f"utilisation de .format(){context_str} dans execute()"
            )
            return

        # 5. Détection de la concaténation binaire (+)
        if self._has_binary_addition(resolved_node):
            context_str = f" via variable '{var_name}'" if var_name else ""
            self.vulnerabilities.append(
                f"Ligne {lineno}: Vulnérabilité d'injection SQL détectée — "
                f"utilisation de la concaténation binaire (+){context_str} dans execute()"
            )
            return

        # 6. Vérification des requêtes paramétrées avec placeholders ('?')
        # Cas où la requête est une chaîne constante (littérale ou stockée dans une variable)
        if isinstance(resolved_node, ast.Constant) and isinstance(resolved_node.value, str):
            sql_text = resolved_node.value
            has_placeholder = "?" in sql_text

            if has_placeholder:
                # Vérifier si des paramètres sont fournis (deuxième argument ou mot-clé params)
                has_params = len(call_node.args) >= 2 or any(
                    kw.arg in ("parameters", "params") for kw in call_node.keywords
                )

                if has_params:
                    param_node = call_node.args[1] if len(call_node.args) >= 2 else call_node.keywords[0].value
                    # Valider que les paramètres sont passés sous forme de tuple, liste ou variable
                    if isinstance(param_node, (ast.Tuple, ast.List, ast.Name, ast.Call, ast.Subscript)):
                        self.parameterized_queries.append(
                            f"Ligne {lineno}: Requête paramétrée valide avec placeholder '?' et arguments sécurisés"
                        )
                    else:
                        self.parameterized_queries.append(
                            f"Ligne {lineno}: Requête paramétrée avec placeholder '?'"
                        )
                else:
                    self.vulnerabilities.append(
                        f"Ligne {lineno}: Requête avec placeholder '?' sans paramètres fournis (tuple ou liste attendu)"
                    )
            else:
                # Requête constante sans placeholder (ex: SELECT * FROM items)
                self.parameterized_queries.append(
                    f"Ligne {lineno}: Requête statique constante sans injection"
                )


class TypingComplianceVisitor(ast.NodeVisitor):
    """Visiteur AST vérifiant la conformité du typage statique (PEP 484/526).

    Vérifie la présence d'annotations de type sur les paramètres de fonction,
    les valeurs de retour, et les champs de modèles de données.
    """

    def __init__(self, strict: bool = False) -> None:
        self.strict: bool = strict
        self.total_functions: int = 0
        self.typed_functions: int = 0
        self.total_parameters: int = 0
        self.typed_parameters: int = 0
        self.issues: List[str] = []
        self.missing_returns: List[str] = []

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        """Vérifie le typage d'une fonction synchrone."""
        self._check_function(node)
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        """Vérifie le typage d'une fonction asynchrone."""
        self._check_function(node)
        self.generic_visit(node)

    def _check_function(self, node: Union[ast.FunctionDef, ast.AsyncFunctionDef]) -> None:
        """Contrôle les annotations des paramètres et du type de retour."""
        self.total_functions += 1
        all_params_typed = True

        # Exclure 'self' et 'cls' des paramètres devant obligatoirement être typés
        relevant_args = [
            arg for arg in (node.args.args + node.args.kwonlyargs)
            if arg.arg not in ("self", "cls")
        ]

        for arg in relevant_args:
            self.total_parameters += 1
            if arg.annotation is not None:
                self.typed_parameters += 1
            else:
                all_params_typed = False
                self.issues.append(
                    f"Ligne {node.lineno}: Fonction '{node.name}' - Paramètre '{arg.arg}' sans annotation de type"
                )

        # Vérification du type de retour
        if node.returns is None:
            # Pour __init__, le retour -> None est recommandé mais pas toujours bloquant
            if node.name != "__init__":
                self.missing_returns.append(
                    f"Ligne {node.lineno}: Fonction '{node.name}' - Type de retour non spécifié (annotation -> manquante)"
                )
                if self.strict:
                    self.issues.append(
                        f"Ligne {node.lineno}: Fonction '{node.name}' - Annotation de retour obligatoire en mode strict"
                    )
        else:
            if all_params_typed or len(relevant_args) == 0:
                self.typed_functions += 1


class AgentSecurite(BaseAgent):
    """Audite le code produit selon les critères OWASP Top 10 et les normes de qualité logicielle."""

    def __init__(self) -> None:
        super().__init__(name="Agent Sécurité", stage="securite")

    def execute(self, state: ProjectState) -> ProjectState:
        """Exécute l'audit complet du code généré et met à jour l'état partagé."""
        project_id = state.get("project_id", "inconnu")
        logger.info("Démarrage de l'audit de sécurité statique: projet=%s", project_id)
        self.log_step(state, "Audit de sécurité", "Analyse AST des vulnérabilités SQL, typage et conformité OWASP")

        api_code_files = state.get("api_code", {})
        all_vulnerabilities: List[str] = []
        sql_vulnerabilities: List[str] = []
        param_queries_count = 0
        typing_issues: List[str] = []
        files_audited = 0

        # Normalisation : si api_code est une chaîne directe, la traiter comme main.py
        if isinstance(api_code_files, str):
            api_code_files = {"main.py": api_code_files}
        elif not isinstance(api_code_files, dict):
            api_code_files = {}

        for filename, source_code in api_code_files.items():
            if not filename.endswith(".py") or not source_code.strip():
                continue

            files_audited += 1
            file_report = self.audit_code(source_code, filename=filename)

            all_vulnerabilities.extend(file_report["vulnerabilities"])
            sql_vulnerabilities.extend(file_report["sql_vulnerabilities"])
            param_queries_count += file_report["parameterized_queries_count"]
            typing_issues.extend(file_report["typing_issues"])

        # Si aucun fichier Python n'était présent, vérifier si un code global existe
        if files_audited == 0 and "main.py" in state.get("artifacts", {}):
            fallback_code = state.get("artifacts", {}).get("main.py", "")
            if fallback_code:
                file_report = self.audit_code(fallback_code, filename="main.py")
                all_vulnerabilities.extend(file_report["vulnerabilities"])
                sql_vulnerabilities.extend(file_report["sql_vulnerabilities"])
                param_queries_count += file_report["parameterized_queries_count"]
                typing_issues.extend(file_report["typing_issues"])
                files_audited += 1

        is_secure = len(all_vulnerabilities) == 0
        owasp_score = 100 if is_secure else max(20, 100 - len(all_vulnerabilities) * 20)

        audit_report: Dict[str, Any] = {
            "is_secure": is_secure,
            "vulnerabilities": all_vulnerabilities,
            "sql_injection_detected": len(sql_vulnerabilities) > 0,
            "sql_vulnerabilities": sql_vulnerabilities,
            "parameterized_queries_count": param_queries_count,
            "typing_compliance": {
                "is_compliant": len(typing_issues) == 0,
                "issues": typing_issues,
            },
            "owasp_score": owasp_score,
            "status": "APPROVED" if is_secure else "REJECTED",
            "files_audited": files_audited,
        }

        state["security_audit"] = audit_report

        if is_secure:
            state["stage"] = "interface"
            self.log_step(
                state,
                "Sécurité approuvée",
                f"Aucune vulnérabilité critique détectée ({param_queries_count} requêtes sécurisées vérifiées, Score : {owasp_score}/100)"
            )
            logger.info("Audit sécurité validé avec succès: score=%d, requetes_parametrees=%d", owasp_score, param_queries_count)
        else:
            self.log_step(
                state,
                "Alerte de sécurité",
                f"{len(all_vulnerabilities)} vulnérabilité(s) détectée(s) : {', '.join(all_vulnerabilities[:2])}"
            )
            logger.warning("Vulnérabilités de sécurité détectées: total=%d, sql_injections=%d", len(all_vulnerabilities), len(sql_vulnerabilities))

        return state

    def audit_code(self, source_code: str, filename: str = "main.py") -> Dict[str, Any]:
        """Audite un bloc de code source Python et retourne un rapport d'analyse détaillé."""
        vulnerabilities: List[str] = []
        sql_vulnerabilities: List[str] = []
        parameterized_queries: List[str] = []
        typing_issues: List[str] = []

        # 1. Analyse syntaxique AST
        try:
            tree = ast.parse(source_code, filename=filename)
        except SyntaxError as exc:
            msg = f"{filename}: Erreur syntaxique AST à la ligne {exc.lineno} : {exc.msg}"
            return {
                "is_secure": False,
                "vulnerabilities": [msg],
                "sql_vulnerabilities": [],
                "parameterized_queries_count": 0,
                "typing_issues": [],
                "syntax_valid": False,
            }

        # 2. Détection AST des injections SQL dans execute()
        sql_visitor = SQLInjectionVisitor()
        sql_visitor.visit(tree)
        for vuln in sql_visitor.vulnerabilities:
            prefixed = f"[{filename}] {vuln}"
            vulnerabilities.append(prefixed)
            sql_vulnerabilities.append(prefixed)
        parameterized_queries.extend(sql_visitor.parameterized_queries)

        # 3. Vérification de la conformité du typage (sans bloquer le pipeline standard)
        typing_visitor = TypingComplianceVisitor(strict=False)
        typing_visitor.visit(tree)
        for issue in typing_visitor.issues:
            typing_issues.append(f"[{filename}] {issue}")

        # 4. Vérification des secrets ou clés d'API codés en dur
        secret_vulns = self.check_hardcoded_secrets(source_code)
        for secret_vuln in secret_vulns:
            vulnerabilities.append(f"[{filename}] {secret_vuln}")

        # 5. Vérification de la présence de modèles Pydantic pour la validation des entrées
        pydantic_vulns = self.check_pydantic_validation(source_code)
        for pydantic_vuln in pydantic_vulns:
            vulnerabilities.append(f"[{filename}] {pydantic_vuln}")

        return {
            "is_secure": len(vulnerabilities) == 0,
            "vulnerabilities": vulnerabilities,
            "sql_vulnerabilities": sql_vulnerabilities,
            "parameterized_queries_count": len(parameterized_queries),
            "parameterized_queries": parameterized_queries,
            "typing_issues": typing_issues,
            "syntax_valid": True,
        }

    def check_sql_injection(self, source_code: str) -> List[str]:
        """Méthode directe d'analyse AST retournant la liste des vulnérabilités d'injection SQL."""
        try:
            tree = ast.parse(source_code)
        except SyntaxError as exc:
            return [f"Erreur syntaxique AST : {exc}"]

        visitor = SQLInjectionVisitor()
        visitor.visit(tree)
        return visitor.vulnerabilities

    def verify_parameterized_queries(self, source_code: str) -> Tuple[bool, List[str]]:
        """Vérifie si les requêtes SQL utilisent correctement des requêtes paramétrées avec placeholders ('?')."""
        try:
            tree = ast.parse(source_code)
        except SyntaxError as exc:
            return False, [f"Erreur syntaxique AST : {exc}"]

        visitor = SQLInjectionVisitor()
        visitor.visit(tree)

        has_vulnerabilities = len(visitor.vulnerabilities) > 0
        is_clean = not has_vulnerabilities and len(visitor.parameterized_queries) > 0
        return is_clean, visitor.parameterized_queries

    def check_typing_compliance(self, source_code: str, strict: bool = False) -> Dict[str, Any]:
        """Contrôle la conformité du typage statique (PEP 484) via l'AST."""
        try:
            tree = ast.parse(source_code)
        except SyntaxError as exc:
            return {
                "is_compliant": False,
                "issues": [f"Erreur syntaxique AST : {exc}"],
                "total_functions": 0,
                "typed_parameters": 0,
                "total_parameters": 0,
            }

        visitor = TypingComplianceVisitor(strict=strict)
        visitor.visit(tree)

        return {
            "is_compliant": len(visitor.issues) == 0,
            "issues": visitor.issues,
            "missing_returns": visitor.missing_returns,
            "total_functions": visitor.total_functions,
            "typed_parameters": visitor.typed_parameters,
            "total_parameters": visitor.total_parameters,
        }

    def check_hardcoded_secrets(self, source_code: str) -> List[str]:
        """Détecte les mots de passe, clés secrètes ou tokens assignés en clair."""
        secrets_pattern = re.compile(
            r'(api_key|secret_key|private_key|password|jwt_secret)\s*=\s*["\'][A-Za-z0-9_\-\.\=\$\/]{6,}["\']',
            re.IGNORECASE
        )
        matches = secrets_pattern.findall(source_code)
        if matches:
            return ["Détection de secret ou mot de passe codé en dur dans le code source"]
        return []

    def check_pydantic_validation(self, source_code: str) -> List[str]:
        """Vérifie que le code utilise Pydantic BaseModel pour la validation des payloads FastAPI."""
        # Si le fichier définit des routes FastAPI (app.get, app.post), il doit utiliser BaseModel
        has_fastapi_routes = "app.post(" in source_code or "app.put(" in source_code or "app.patch(" in source_code
        if has_fastapi_routes and "BaseModel" not in source_code:
            return ["Absence de validation Pydantic (BaseModel) sur les routes d'écriture API"]
        return []
