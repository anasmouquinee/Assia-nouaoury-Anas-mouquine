import json
from pathlib import Path

history_path = Path("data/active_learning_history.json")
if history_path.exists():
    history = json.loads(history_path.read_text(encoding="utf-8"))
    print(f"Total history entries: {len(history)}")
    failed = [h for h in history if not h.get("archetype_match") or h.get("status") != "EXCELLENT" or h.get("retrained")]
    print(f"Sub-optimal or retrained entries: {len(failed)}")
    for h in failed[-10:]:
        print("---")
        print(f"Iter {h.get('iteration')} [{h.get('source')}]:")
        print(f"  Prompt: '{h.get('prompt')}'")
        print(f"  Expected: {h.get('expected_archetype')} | Predicted: {h.get('predicted_archetype')}")
        print(f"  Score: {h.get('alignment_score')} | Status: {h.get('status')}")
        print(f"  Details: {h.get('details')}")
else:
    print("History file not found.")
