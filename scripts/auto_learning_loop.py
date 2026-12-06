"""Script CLI d'exécution et de suivi en temps réel de l'Auto-Apprentissage Continu (TP5).

Permet de lancer des cycles autonomes d'évaluation, génération de prompts et ré-entraînement.
Utilisable en ligne de commande avec affichage visuel des métriques.
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

# Ajouter la racine du projet
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from models.auto_learner import AutoLearningEngine


def run_cli_loop(iterations: int = 5, mode: str = "synthetic", api_key: str = None) -> None:
    print("=" * 75)
    print(" 🧠 USINE LOGICIELLE : BOUCLE D'AUTO-APPRENTISSAGE & BENCHMARK CONTINU")
    print("=" * 75)
    print(f"[*] Mode de génération : {mode.upper()}")
    print(f"[*] Nombre d'itérations programmées : {iterations}")
    if mode == "gemini":
        has_key = bool(api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"))
        print(f"[*] Clé Gemini API configurée : {'OUI' if has_key else 'NON (Repli synthétique actif)'}")
    print("=" * 75 + "\n")

    engine = AutoLearningEngine()

    for i in range(1, iterations + 1):
        print(f"\n[🔄 Essai {i}/{iterations}] Démarrage de l'itération...")
        t_start = time.perf_counter()

        eval_res, summary = engine.run_cycle(mode=mode, gemini_api_key=api_key)
        duration = round(time.perf_counter() - t_start, 2)

        match_icon = "✅" if eval_res.archetype_match else "❌"
        test_icon = "✅" if eval_res.pytest_status == "PASS" else "❌"
        sec_icon = "🛡️" if eval_res.owasp_score == 100 else "⚠️"

        print(f" 📝 Prompt généré      : \"{eval_res.prompt}\"")
        print(f" 🎯 Archétype attendu  : {eval_res.expected_archetype}")
        print(f" 🔮 Archétype prédit   : {eval_res.predicted_archetype} ({eval_res.confidence * 100:.1f}%) {match_icon}")
        print(f" 🧪 Tests Pytest       : {eval_res.pytest_status} {test_icon} | Audit OWASP : {eval_res.owasp_score}/100 {sec_icon}")
        print(f" 📊 Score d'alignement : {eval_res.alignment_score * 100:.1f}% [{eval_res.status}] en {duration}s")

        if eval_res.retrained:
            print(" 🔄 [ACTION RÉ-ENTRAÎNEMENT] Écart détecté -> Modèle ré-entraîné et mis à jour !")
        else:
            print(" 🌟 Résultat conforme aux critères d'exactitude.")

        print(f" 📈 Précision cumulée : {summary['accuracy_rate']}% | Pytest Pass : {summary['pytest_pass_rate']}% | Total ré-entraînements : {summary['retraining_count']}")
        print("-" * 75)

    print("\n" + "=" * 75)
    print(" 🏁 RAPPORT CONSOLIDÉ DE L'AUTO-APPRENTISSAGE")
    print("=" * 75)
    final_summary = engine.get_summary_metrics()
    print(f" • Total d'essais cumulés          : {final_summary['total_tries']}")
    print(f" • Taux de précision globale       : {final_summary['accuracy_rate']} %")
    print(f" • Taux de passage pytest          : {final_summary['pytest_pass_rate']} %")
    print(f" • Score de conformité OWASP moyen : {final_summary['avg_owasp_score']} / 100")
    print(f" • Score d'alignement moyen        : {final_summary['avg_alignment'] * 100:.1f} %")
    print(f" • Ré-entraînements déclenchés     : {final_summary['retraining_count']}")
    print(f" • Échantillons actifs stockés     : {final_summary['active_samples_count']}")
    print("=" * 75)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Boucle d'auto-apprentissage et d'évaluation continue")
    parser.add_argument("--iterations", "-n", type=int, default=5, help="Nombre de cycles à exécuter")
    parser.add_argument("--mode", "-m", type=str, default="synthetic", choices=["synthetic", "gemini"], help="Mode de génération de prompt")
    parser.add_argument("--key", "-k", type=str, default=None, help="Clé API Gemini (optionnelle)")
    args = parser.parse_args()

    run_cli_loop(iterations=args.iterations, mode=args.mode, api_key=args.key)

