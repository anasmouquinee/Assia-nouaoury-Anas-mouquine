"""Module du modèle IA propre pour la classification des besoins et l'architecture logicielle.
Utilise Scikit-Learn pour la vectorisation TF-IDF et la régression logistique.
"""
from __future__ import annotations

from typing import Any, Dict, List
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline


class SoftwareClassifierModel:
    """Modèle combiné de classification NLP pour les besoins logiciels."""

    def __init__(self):
        # Pipeline pour classifier le type de tâche (REST_API_CRUD vs WEB_SHOWCASE)
        self.task_pipeline = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1)),
            ("clf", LogisticRegression(random_state=42, max_iter=200))
        ])
        # Pipeline pour prédire le pattern d'architecture
        self.arch_pipeline = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1)),
            ("clf", LogisticRegression(random_state=42, max_iter=200))
        ])

    def fit(self, prompts: List[str], task_types: List[str], archs: List[str]):
        """Entraîne les deux pipelines sur les données textuelles."""
        self.task_pipeline.fit(prompts, task_types)
        self.arch_pipeline.fit(prompts, archs)

    def predict(self, prompt: str) -> Dict[str, Any]:
        """Prédit le type de tâche et le patron d'architecture à partir d'un prompt."""
        task_pred = self.task_pipeline.predict([prompt])[0]
        task_proba = max(self.task_pipeline.predict_proba([prompt])[0])
        arch_pred = self.arch_pipeline.predict([prompt])[0]

        is_web = (task_pred == "WEB_SHOWCASE")
        domain = "Web & Vitrine" if is_web else "API Backend & Données"

        return {
            "prompt": prompt,
            "predicted_task_type": task_pred,
            "confidence": round(float(task_proba), 4),
            "predicted_architecture": arch_pred,
            "predicted_domain": domain,
        }
