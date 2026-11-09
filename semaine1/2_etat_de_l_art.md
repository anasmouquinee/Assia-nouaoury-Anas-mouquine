# Livrable 2 : État de l'Art & Choix Techniques (Semaine 1)

**Cours :** Développement et déploiement d'applications intelligentes (Prof. A. Larhlimi)  
**Projet n° 20 :** *Agent multi-agents de développement logiciel*  
**Rédactrice :** Assia Nouaoury (Membre B)  
**Relecteur :** Anas Mouqine (Membre A)  
**Statut :** Soumis à validation encadrant  

---

## 1. Introduction et Périmètre de l'Étude

L'objectif de cet état de l'art est d'analyser les approches existantes en matière d'automatisation du génie logiciel par l'intelligence artificielle, d'étudier les architectures multi-agents et les mécanismes de génération de code, puis de justifier rigoureusement le choix de notre framework d'orchestration et de notre modèle d'apprentissage.

Cette étude s'articule autour de trois axes fondamentaux :
1. **Les architectures multi-agents appliquées au génie logiciel** (paradigmes de communication, coordination et passage de relais).
2. **Les modèles de génération de code et de traitement du langage naturel** (LLMs cloud propriétaires vs modèles locaux open-source vs pipelines de Machine Learning supervisés).
3. **Les frameworks et moteurs d'orchestration** (comparatif des solutions existantes et justification de notre moteur d'état partagé).

---

## 2. Étude de l'Existant : Systèmes Multi-Agents en Génie Logiciel

Ces dernières années, plusieurs travaux pionniers ont démontré la supériorité des architectures multi-agents sur les modèles génératifs monolithiques pour la résolution de tâches complexes.

```
+-----------------------------------------------------------------------------------+
|                        PAYSAGE DES SYSTÈMES MULTI-AGENTS                          |
|                                                                                   |
|  [ ChatDev ]                [ MetaGPT ]                  [ AutoGen / CrewAI ]    |
|  - Cascade Waterfall        - Standard Operating Proc.   - Conversations libres  |
|  - Chat Chains par paires   - Publish / Subscribe        - Rôles hiérarchiques   |
|  - Rôles de type entreprise - Artefacts structurés (PRD) - Exécution de scripts  |
+-----------------------------------------------------------------------------------+
```

### 2.1 ChatDev (Sun et al., 2023 — Tsinghua University)
- **Principe :** ChatDev simule une entreprise logicielle virtuelle organisée selon le modèle classique en cascade (*Waterfall*). Les agents incarnent des rôles spécifiques (CEO, CPO, CTO, Programmeur, Testeur, Réviseur).
- **Communication :** Repose sur le concept de *Chat Chains* (chaînes de dialogue), où deux agents discutent en plusieurs tours pour résoudre une sous-tâche (ex. : le CTO et le Programmeur conviennent du framework).
- **Forces :** Bonne décomposition des étapes, séparation claire des rôles.
- **Limites :** Indéterminisme élevé dans les conversations libres, risque d'hallucinations en chaîne si un agent valide une erreur du précédent, absence de mémoire d'état typée formelle, dépendance critique à des APIs externes payantes (OpenAI GPT-4).

### 2.2 MetaGPT (Hong et al., 2023 — DeepWisdom)
- **Principe :** MetaGPT intègre des procédures opérationnelles standardisées (*Standard Operating Procedures - SOPs*) issues du génie logiciel traditionnel. Chaque agent produit des livrables formels et standardisés : PRD (Product Requirement Document), diagrammes UML, schémas d'architecture et code source.
- **Communication :** Utilise un bus de messages avec un paradigme publication/abonnement (*Pub/Sub*).
- **Forces :** Qualité documentaire élevée, réduction du bruit conversationnel grâce aux artefacts structurés.
- **Limites :** Poids architectural important, courbe d'apprentissage abrupte, rigidité des templates et coût d'inférence très élevé.

### 2.3 AutoGen (Microsoft, 2023)
- **Principe :** Framework orienté conversations multi-agents configurables avec support pour l'exécution locale de code dans un conteneur ou environnement Docker.
- **Forces :** Extensibilité, support natif de l'humain dans la boucle (*Human-in-the-Loop*).
- **Limites :** Manque d'opinion sur le cycle de vie logiciel (aucun respect strict imposé des 6 étapes du génie logiciel), risque de boucles de discussion infinies sans critères stricts de terminaison.

### 2.4 CrewAI
- **Principe :** Orchestration basée sur des équipes d'agents dotés de rôles, de contextes d'expertise et d'objectifs précis, exécutant des séquences de tâches ordonnées ou hiérarchisées.
- **Forces :** Syntaxe Python accessible et intégration facile d'outils tiers.
- **Limites :** Gestion de l'état partagé globale souvent opaque, couplage fort avec des providers de LLMs externes cloud.

---

### 2.5 Tableau Comparatif Synthétique

| Critère d'Évaluation | ChatDev | MetaGPT | AutoGen | CrewAI | **Notre Projet (Multi-Agents #20)** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Paradigme de coordination** | Chat Chains en cascade | SOPs & Pub/Sub | Dialogue ouvert | Séquence / Hiérarchie | **StateGraph Blackboard Typé** |
| **Respect des 6 étapes du cours** | Partiel | Partiel | Non imposé | Non imposé | **Strict (Cadrage ➔ Paquet)** |
| **Boucle arrière d'auto-guérison** | Non formalisée | Oui (partielle) | Manuel | Non natif | **Automatisée (Pytest + OWASP, max 3)** |
| **Dépendance LLM externe** | Obligatoire (Cloud) | Obligatoire (Cloud) | Obligatoire (Cloud) | Obligatoire (Cloud) | **Zéro (Modèle IA Propre Local)** |
| **Vérifiabilité & Déterminisme** | Faible | Moyenne | Faible | Moyenne | **Forte (AST, Typage strict, Pytest)** |
| **Ressources matérielles requises** | Connexion Web + Clés | GPU / Cloud | Connexion Web | Connexion Web | **Exécution locale légère (< 100 Mo)** |

---

## 3. Étude de la Génération de Code et des Modèles IA

L'un des objectifs fondamentaux du TP1 / Semaine 1 est le choix éclairé de la technologie d'intelligence artificielle assurant l'analyse, la structuration et la génération logicielle.

### 3.1 Familles de Modèles Disponibles

```
+-----------------------------------------------------------------------------------+
|                        PANORAMA DES TECHNOLOGIES IA TESTÉES                       |
|                                                                                   |
|  1. LLMs Cloud Propriétaires      2. LLMs Open-Source Locaux     3. ML Supervisé  |
|  (GPT-4, Claude 3.5, Gemini)      (CodeLlama, DeepSeek 7B)       & Pipeline NLP   |
|  - Très haute puissance           - Autonomie complète           - Scikit-Learn   |
|  - Coût par requête élevé         - Empreinte VRAM lourde        - Modèle propre  |
|  - Dépendance réseau / quotas     - Temps d'inférence long       - Temps < 5 ms   |
|  - Boîte noire non vérifiable     - Risque d'erreur syntaxique   - 100% autonome  |
+-----------------------------------------------------------------------------------+
```

#### A. LLMs Cloud Propriétaires (OpenAI GPT-4, Claude 3.5 Sonnet, Gemini API)
- *Avantages :* Compréhension du langage naturel très fine, capacité à générer du texte fluide.
- *Inconvénients majeurs :* Coût récurrent par requête ($/token), latence réseau imprévisible, risque de rupture de service en cas de quota dépassé, confidentialité non garantie (fuite de spécifications), non-reproductibilité des résultats d'un run à l'autre, et non-respect de l'esprit du cours qui demande de maîtriser et entraîner son propre modèle.

#### B. LLMs Open-Source Locaux (DeepSeek-Coder 7B, CodeLlama, StarCoder)
- *Avantages :* Autonomie locale, pas de transfert de données vers des serveurs tiers.
- *Inconvénients majeurs :* Nécessite des cartes graphiques puissantes (VRAM > 16 Go avec quantification), temps d'inférence de plusieurs secondes par étape, risques d'erreurs syntaxiques nécessitant de multiples recalculs.

#### C. Modèles de Machine Learning & NLP Supervisés Locaux (Approche Retenue)
- *Principe :* Entraînement supervisé d'un pipeline complet Scikit-Learn combinant la vectorisation sémantique (`TfidfVectorizer(ngram_range=(1, 2))`), un classifieur multi-tâches robuste (`LogisticRegression(class_weight='balanced')`), et un moteur d'extraction sémantique d'entités métiers ([`models/nlp_engine.py`](../models/nlp_engine.py)).
- *Avantages déterminants :*
  - **100 % reproductible et autonome :** S'exécute sur n'importe quelle machine sans carte graphique dédiée ni connexion Internet.
  - **Temps d'inférence instantané (< 5 ms) :** Permet une réactivité immédiate dans l'interface et l'API.
  - **Zéro coût par requête :** Aucun compte cloud ni clé d'API requis.
  - **Vérifiabilité mathématique :** Métriques d'évaluation objectives (Accuracy, F1-score, matrice de confusion) traçables avec MLflow.
  - **Exactitude syntaxique absolue :** Les modèles Pydantic et le code FastAPI sont synthétisés à partir des prédictions de l'IA et validés statiquement par l'analyseur syntaxique Python (`ast.parse`), garantissant 0 erreur de compilation.

---

### 3.2 Datasets Industriels et Open-Source Retenus

Pour entraîner et évaluer notre modèle supervisé, nous avons collecté et consolidé **8 123 enregistrements réels** issus de benchmarks reconnus en génie logiciel :

1. **Hugging Face — `Gabrielkdc/endpoints-userstories` (94 user stories réelles) :**
   Associe directement des exigences en langage naturel à des méthodes HTTP (`GET`, `POST`, `PUT`, `DELETE`), des signatures de routes API (`/users`, `/posts`, `/records`) et des structures de requêtes.
2. **GitHub / Kaggle — `FNFC (Functional / Non-Functional Classification)` (7 060 exigences) :**
   Grand corpus académique catégorisant les besoins logiciels en exigences fonctionnelles (`F`), sécurité OWASP (`SE`), performance (`PE`), disponibilité (`A`) et interface utilisateur (`LF`).
3. **GitHub — `PROMISE Requirements Dataset` (969 exigences industrielles) :**
   Jeu de données de référence historique en ingénierie logicielle pour l'évaluation des classifieurs de spécifications.
4. **Corpus Applicatif Bilingue (50+ projets multi-secteurs) :**
   Couvre les métiers concrets (Bibliothèques, Cliniques vétérinaires, Hôtellerie, Restauration, Gestion d'étudiants, Flotte de transport, Recrutement RH, E-commerce, etc.).

---

## 4. Choix du Framework d'Orchestration

Après analyse comparative de LangGraph, CrewAI et AutoGen, nous avons fait le choix stratégique de concevoir un **Moteur d'Orchestration à base de Graphe d'États et Mémoire Partagée (StateGraph Blackboard Pattern)**, directement développé en Python 3.11+.

### Justification Technique et Méthodologique :
1. **Application stricte de la règle directrice du projet :**
   > *« Readability and Order > Speed and Complex Interconnections »*
   Les frameworks existants imposent des abstractions lourdes et des dépendances cachées qui nuisent à la lisibilité et à l'auditabilité du code.
2. **Typage strict et contrat d'interface (`ProjectState`) :**
   Chaque étape transmet et enrichit un dictionnaire typé (`models/state.py`) sérialisable immédiatement en JSON sur disque, garantissant l'indépendance de chaque agent selon le principe de Responsabilité Unique (**SRP** de SOLID).
3. **Maîtrise déterministe de la boucle arrière (Auto-Guérison) :**
   L'orchestrateur contrôle précisément la condition de renvoi du code entre l'Agent Testeur/Sécurité et l'Agent Développeur, avec un garde-fou strict plafonné à 3 itérations pour prévenir toute boucle infinie.
4. **Logging bas-cardinalité :**
   Chaque étape consigne des messages stables et typés dans le journal d'audit (`state["history"]`), permettant un monitoring lisible sans surcharge.

---

## 5. Synthèse des Décisions Techniques pour le Projet

| Domaine | Solution Retenue | Alternatives Écartées | Justification Clé |
| :--- | :--- | :--- | :--- |
| **Framework d'Orchestration** | **StateGraph Blackboard Typé** (sur mesure en Python) | LangGraph, AutoGen, CrewAI | Simplicité (KISS), robustesse, zéro abstraction superflue, contrôle déterministe de la rétroaction. |
| **Modèle IA** | **Pipeline Scikit-Learn NLP Supervisé** (`models/software_model.joblib`) | LLMs Cloud (OpenAI, Gemini), LLMs locaux 7B | 100 % local, zéro coût, temps d'inférence < 5 ms, conformité aux exigences académiques d'entraînement propre. |
| **Données d'Apprentissage** | **8 123 exigences réelles** (Hugging Face + FNFC GitHub + Prompts métiers) | Jeu de données factice de 5 cas | Généralisation à tout domaine métier arbitraire (Santé, Culture, Hôtellerie, etc.). |
| **Backend & API** | **FastAPI + Pydantic v2** | Flask, Django | Typage statique, validation automatique des schémas, documentation OpenAPI Swagger native. |
| **Validation du Code** | **Sandbox pytest + Audit OWASP + AST** | Exécution non contrôlée | Aucun code généré n'est validé sans tests unitaires et vérification des failles d'injection. |
| **Interface Utilisateur** | **Pur Vanilla CSS (variables `:root`) + HTML5 + Streamlit** | Tailwind CSS, React lourd | Respect absolu de la règle du projet, pas de dépendance npm superflue, rapidité et clarté. |
| **Déploiement** | **Docker multi-stage + Compose + GitHub Actions** | Kubernetes managé | Léger, reproductible, vérifiable sur poste standard. |

