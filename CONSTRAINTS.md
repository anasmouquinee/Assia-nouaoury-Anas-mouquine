# Constraints & Quality Contract

**Project:** Multiagent Software  
**Location:** `C:\Users\anasm\Documents\ai-dev\multiagent-software`  

---

## 1. Non-Negotiable Core Philosophy
> **"Readability and Order > Speed and Complex Interconnections"**

- **SOLID Principles**: Every agent has a single, unambiguous responsibility.
- **KISS**: Strive for straightforward, self-documenting code. Do not introduce overly complex multi-agent frameworks when clean, typed state machines achieve the goal cleanly.
- **DRY**: Shared logic (model inference, schema validation, disk writes) resides in `models/` and `models/agents/base.py`.
- **Low-Cardinality Logging**: Every agent step and handoff logs structured, stable messages (e.g. `logger.info("Agent Analyste finished Cadrage", extra={"stage": "cadrage"})`).

---

## 2. Architectural Floor
- **Pipeline Order**: Must strictly execute the 6 stages in order:
  1. `Cadrage` (Analysis & Scope)
  2. `Modèle` (Architecture & Schemas)
  3. `API` (Backend Service & Routers)
  4. `Tests` (Pytest Execution & Security Audit)
  5. `Interface` (User Interface / Streamlit)
  6. `Paquet` (Docker & DevOps packaging)
- **Backward Loop Ceiling**: A failing test or security rejection routes back to `API` / `Modèle` with max **3** iterations. If it fails 3 times, gracefully halt and output diagnostics.
- **Real Verification**: Tests must be verified using real `subprocess` execution with exit code inspection, not mock simulations.

---

## 3. Storage Location Rules
- All source files, tests, and outputs must remain inside `C:\Users\anasm\Documents\ai-dev\multiagent-software\`.
- Never create or place files in `.gemini/antigravity/scratch`.

