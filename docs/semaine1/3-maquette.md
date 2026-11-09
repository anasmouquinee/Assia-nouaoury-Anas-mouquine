# Livrable 3 : Maquette globale

**Projet n° 20 :** Agent multi-agents de développement logiciel  
**Cours :** Développement et déploiement d'applications intelligentes (Prof. A. Larhlimi)  
**Rédacteur :** Anas Mouqine (Membre A)  
**Relectrice :** Assia Nouaoury (Membre B)  
**Date :** 9 Novembre 2026  
**Fichiers associés :** `docs/semaine1/img/`  

---

### 3.1 Schéma d'architecture globale

```mermaid
flowchart TD
    User([Utilisateur / Développeur]) -->|Saisie du prompt| UI[Studio Web / Streamlit :8000 & :8501]
    UI -->|Requête POST /api/projects/generate| API[API FastAPI Backend]
    
    subgraph ORCHESTRATEUR ["Orchestrateur Central (MultiAgentOrchestrator)"]
        State[("État Partagé : ProjectState (Blackboard)")]
        
        A1[1. Agent Analyste\nCadrage & User Stories] -->|01_cadrage_spec.md| State
        State --> A2[2. Agent Architecte\nModèle & Schémas Pydantic]
        A2 -->|modele_arch.json| State
        State --> A3[3. Agent Développeur\nCode Source FastAPI]
        A3 -->|main.py / routers| State
        State --> A4[4. Agents Testeur & Sécurité\nPytest & Audit OWASP]
        
        A4 -.->|Échec : traceback & logs| A3
        A4 -->|Succès : Code 0 & 100/100| A5[5. Agent UI\nHTML5, Vanilla CSS & JS]
        A5 -->|public/ & ui_app.py| State
        State --> A6[6. Agent DevOps\nDockerfile & Compose]
        A6 -->|Artefacts complets| Target[Dossier output/projet-genere/]
    end
    
    Target -->|Rendu & Prévisualisation| UI
    UI -->|Visualisation des 6 étapes| User
```

### 3.2 Légende du schéma
- **Studio Web / Streamlit (F3) :** Interface interactive de saisie et de supervision de la progression des agents.
- **FastAPI Backend (F1, F3) :** Point d'entrée REST de contrôle et de sérialisation des états.
- **ProjectState (F1) :** Mémoire partagée typée stockant les artefacts de chaque étape.
- **Agents 1 à 6 (F1) :** Modules logiciels spécialisés produisant séquentiellement le projet complet selon le cycle du cours (*Cadrage ➔ Modèle ➔ API ➔ Tests ➔ Interface ➔ Paquet*).
- **Boucle arrière A4 ➔ A3 (F2) :** Mécanisme de correction automatique en cas d'échec des tests ou de faille de sécurité (plafond à 3 itérations).
- **Dossier output/ (F1) :** Dossier cible contenant le projet final prêt à être exécuté ou conteneurisé.

### 3.3 Maquette des écrans

| Écran | Emplacement | Fonctionnalités affichées | Action principale de l'utilisateur |
| --- | --- | --- | --- |
| **Écran 1 : Centre de Pilotage Studio** | `docs/semaine1/img/ecran1_studio.png` | Saisie de la demande logicielle, boutons d'exemples rapides (F1, F3) | Saisir le prompt et cliquer sur « 🚀 Lancer l'Orchestration » |
| **Écran 2 : Pipeline des 6 Agents** | `docs/semaine1/img/ecran2_pipeline.png` | Visualisation en direct des statuts des agents et compteur de rétroaction (F1, F2) | Observer la validation séquentielle et le passage des jalons |
| **Écran 3 : Explorateur d'Artefacts & Prévisualisation** | `docs/semaine1/img/ecran3_artefacts.png` | Onglets pour Cadrage, Modèle, API, Tests, Site Web direct et Docker (F1, F3) | Tester le site web directement dans l'iframe ou copier le code source |

### 3.4 Parcours utilisateur
1. **Écran A (Accueil) :** L'utilisateur arrive sur le Studio (`http://localhost:8000`). Il choisit un modèle préconfiguré ou saisit une demande personnalisée.
2. **Action :** Il clique sur *« Lancer l'Orchestration des 6 Agents »*.
3. **Écran B (Progression) :** Le pipeline s'anime : l'Analyste passe au vert, puis l'Architecte, le Développeur, le Testeur (qui exécute `pytest`), l'Agent UI et le DevOps.
4. **Écran C (Résultats) :** La section des résultats apparaît : les métriques affichent le statut `COMPLET`, 0 échec et 100/100 en sécurité. L'utilisateur peut immédiatement interagir avec le site web généré dans l'iframe ou inspecter les codes sources.

### Critères d'acceptation (Vérifiés par la relectrice Assia Nouaoury)
- [x] Chaque composant du livrable 1 apparaît dans le schéma.
- [x] Le parcours d'une requête se suit de bout en bout sur le schéma.
- [x] Chaque fonctionnalité du MVP (F1, F2, F3) est visible sur au moins un écran.
- [x] Le schéma Mermaid est valide et testé.
- [x] Les agents et leurs flux d'échange sont représentés.
