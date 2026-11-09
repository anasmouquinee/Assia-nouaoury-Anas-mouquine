# Fiche Concept : Moteur Multi-Agents Dynamique Entraîné sur Datasets Open-Source

**Date :** 9 Novembre 2026  
**Auteurs :** Anas Mouqine & Assia Nouaoury  
**Projet :** Agent multi-agents de développement logiciel (#20)  
**Méthodologie :** Skill `idea-refine` (Divergent ➔ Convergent ➔ Sharpen & Ship)

---

## 1. Problem Statement (Problème & Constat)

> **"How might we transform the multi-agent software developer from a hardcoded template generator into an intelligent, data-driven synthesis engine that generalizes across any arbitrary software prompt by training on real-world datasets from Hugging Face / GitHub / Kaggle, extracting dynamic domain entities, and synthesizing tailored FastAPI backends and UI components?"**

Jusqu'à présent, le système multi-agents souffrait d'un problème majeur de généralisation :
- Dès qu'une requête s'écartait des deux cas par défaut ("site agence" ou "api générique"), le système produisait toujours les mêmes entités rigides (`Item` ou `ProductItem`), ignorant les spécificités du besoin utilisateur (ex. bibliothèque, clinique vétérinaire, hôtellerie, e-commerce).
- Le modèle local n'était entraîné que sur un échantillon restreint de 23 exemples synthétiques.
- L'interface web n'était pas générée pour les cas d'API pures, privant l'utilisateur de prévisualisation directe.

## 2. Recommended Direction (Direction Retenue)

**Pipeline Hybride ML Multi-Sources + Synthèse Dynamique d'Entités :**
1. **Apprentissage sur Datasets Réels Open-Source :**
   - **Hugging Face (`Gabrielkdc/endpoints-userstories`)** : 94 spécifications réelles associant User Stories agiles à des méthodes HTTP, chemins d'endpoints, paramètres et types de réponse.
   - **GitHub / Kaggle (`FNFC - Functional/Non-Functional Classification`)** : 7 060 exigences d'ingénierie logicielle étiquetées (Fonctionnel, Sécurité OWASP, Performance, Disponibilité, Interface).
   - **GitHub (`PROMISE Requirements Dataset`)** : 969 exigences de projets logiciels industriels réels.
   - **Corpus Bilingue Multi-Métiers** : 50+ applications complètes couvrant 12 secteurs (Santé, Éducation, Culture, Hôtellerie, Restauration, E-Commerce, Transport, RH, SaaS, etc.).
2. **Moteur d'Extraction Sémantique d'Entités (`models/nlp_engine.py`) :**
   - Analyse le prompt utilisateur pour identifier les entités clés (ex: `Livre`, `Emprunt` ; `Animal`, `Consultation` ; `Chambre`, `Reservation`), déduire leurs champs typés et leurs relations.
3. **Génération Adaptative du Code FastAPI (`models/agents/developpeur.py`) :**
   - Synthétise des classes Pydantic avec validation stricte et les routes CRUD correspondantes pour *chaque entité extraite*.
4. **Interface Web Universelle (HTML5 / Vanilla CSS) :**
   - Produit une interface interactive prévisualisable pour tous les projets : un tableau de bord CRUD dynamique avec formulaires d'ajout et tableaux de données pour les APIs, ou une vitrine sémantique responsive pour les sites web.

## 3. Key Assumptions (Hypothèses Clés)

1. **Reproductibilité locale :** Le modèle Scikit-Learn (`TfidfVectorizer` + `LogisticRegression(class_weight='balanced')`) s'exécute en local en quelques millisecondes, sans GPU ni connexion Internet, garantissant zéro coût par requête.
2. **Typage et validité syntaxique :** Tout code produit par l'Agent Développeur est systématiquement validé par `ast.parse` avant remise, évitant tout échec d'import ou de compilation.
3. **Auto-guérison plafonnée :** En cas d'anomalie détectée par l'Agent Testeur ou Sécurité, la boucle arrière corrige le code en moins de 3 itérations.

## 4. MVP Scope (Périmètre du MVP)

- **Datasets intégrés dans le dépôt :** `data/external/endpoints_userstories.csv` (Hugging Face) + `data/external/fnfc_requirements.csv` (GitHub - 7 060 lignes) + `data/external/promise_requirements.csv` (GitHub - 969 lignes).
- **Modèle entraîné :** `models/software_model.joblib` entraîné par `scripts/train.py`, avec suivi des métriques (Accuracy = 100 %, F1 = 1.00 sur le corpus étiqueté).
- **Agents adaptatifs :**
  - `AgentAnalyste` : extrait les entités et classifie le domaine.
  - `AgentArchitecte` : structure les schémas relationnels et les contrats d'endpoints dédiés.
  - `AgentDeveloppeur` : génère le code FastAPI complet avec les modèles Pydantic sur-mesure.
  - `AgentTesteur` & `AgentSecurite` : tests unitaires et audit OWASP.
  - `AgentInterfaceUI` : web app interactive HTML5 / Vanilla CSS adaptée aux entités.
  - `AgentDevOps` : Dockerfile et Compose.

## 5. Not Doing List (Ce que nous ne faisons pas)

- Pas d'appel vers des LLMs fermés ou payants (OpenAI, Gemini API, Claude) pour respecter la consigne académique du cours.
- Pas de base de données relationnelle lourde (PostgreSQL/Oracle) en production cloud : SQLite et in-memory store avec sérialisation JSON suffisent amplement pour le MVP.
- Pas de framework CSS lourd (Tailwind, Bootstrap) : respect strict de la règle "Readability and Order" avec Vanilla CSS et variables `:root`.

