"""Outil interactif en ligne de commande pour tester le modèle IA propre.
Usage:
    python scripts/test_prompt.py "Créer une API de gestion des étudiants avec notes"
    python scripts/test_prompt.py --interactive
"""
from __future__ import annotations

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

MODEL_PATH = BASE_DIR / "models" / "software_model.joblib"
import joblib


def test_single_prompt(prompt: str):
    if not MODEL_PATH.exists():
        print(f"[!] Erreur: modèle introuvable dans {MODEL_PATH}. Lancez 'python scripts/train.py' d'abord.")
        return

    model = joblib.load(MODEL_PATH)
    res = model.predict(prompt)

    print("\n" + "=" * 70)
    print(f" 🔍 RÉSULTAT DE L'INFÉRENCE DU MODÈLE IA PROPRE")
    print("=" * 70)
    print(f" 📝 Prompt analysé      : \"{prompt}\"")
    print(f" 🎯 Archétype prédit    : {res['predicted_task_type']}")
    print(f" 📊 Confiance du modèle : {res['confidence'] * 100:.1f} %")
    print(f" 🏗️ Architecture cible  : {res['predicted_architecture']}")
    print(f" 🛡️ Sécurité OWASP      : {res['security_tier']}")
    print("=" * 70 + "\n")


def interactive_mode():
    if not MODEL_PATH.exists():
        print(f"[!] Erreur: modèle introuvable dans {MODEL_PATH}.")
        return

    model = joblib.load(MODEL_PATH)
    print("=" * 70)
    print(" Mode interactif : Saisissez vos besoins logiciels (ou 'quit' pour sortir)")
    print("=" * 70)
    while True:
        try:
            prompt = input("\n👉 Votre besoin logiciel : ").strip()
            if not prompt or prompt.lower() in ("quit", "exit", "q"):
                print("Au revoir !")
                break
            res = model.predict(prompt)
            print(f"  ➜ Archétype   : {res['predicted_task_type']} ({res['confidence']*100:.1f}%)")
            print(f"  ➜ Architecture: {res['predicted_architecture']}")
            print(f"  ➜ Sécurité    : {res['security_tier']}")
        except (KeyboardInterrupt, EOFError):
            print("\nSortie du mode interactif.")
            break


if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] in ("--interactive", "-i"):
            interactive_mode()
        else:
            test_single_prompt(" ".join(sys.argv[1:]))
    else:
        # Cas par défaut si aucun argument n'est fourni
        test_single_prompt("Créer une API de gestion des étudiants avec notes et filières")
