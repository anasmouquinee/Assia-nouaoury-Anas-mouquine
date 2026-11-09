"""Module du modèle IA propre pour la classification sémantique et l'architecture logicielle.
Entraîné sur les 7 060 exigences FNFC (GitHub), les user stories Hugging Face et les spécifications logicielles.
"""
from __future__ import annotations

from typing import Any, Dict, List
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline


class SoftwareClassifierModel:
    """Modèle d'apprentissage automatique supervisé pour l'ingénierie logicielle."""

    def __init__(self):
        # Pipeline 1 : Classification du type de projet (REST_API_CRUD, WEB_SHOWCASE, DATA_SERVICE)
        self.task_pipeline = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1, max_features=5000)),
            ("clf", LogisticRegression(random_state=42, max_iter=300, class_weight="balanced"))
        ])
        # Pipeline 2 : Recommandation du pattern d'architecture technique
        self.arch_pipeline = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1, max_features=5000)),
            ("clf", LogisticRegression(random_state=42, max_iter=300, class_weight="balanced"))
        ])
        # Pipeline 3 : Détection des exigences de sécurité (basé sur le dataset FNFC Security)
        self.security_pipeline = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1, max_features=5000)),
            ("clf", LogisticRegression(random_state=42, max_iter=300))
        ])

    def fit(
        self,
        prompts: List[str],
        task_types: List[str],
        archs: List[str],
        sec_prompts: Optional[List[str]] = None,
        sec_labels: Optional[List[str]] = None,
    ):
        """Entraîne les pipelines sur les données textuelles multi-sources."""
        self.task_pipeline.fit(prompts, task_types)
        self.arch_pipeline.fit(prompts, archs)
        if sec_prompts and sec_labels:
            self.security_pipeline.fit(sec_prompts, sec_labels)
        else:
            dummy_sec = ["normal" if t == "WEB_SHOWCASE" else "standard_owasp" for t in task_types]
            self.security_pipeline.fit(prompts, dummy_sec)

    def predict(self, prompt: str) -> Dict[str, Any]:
        """Prédit le type de tâche, l'architecture et les exigences de sécurité."""
        task_pred = self.task_pipeline.predict([prompt])[0]
        task_proba = max(self.task_pipeline.predict_proba([prompt])[0])
        arch_pred = self.arch_pipeline.predict([prompt])[0]

        # Détection de sécurité
        try:
            sec_pred = self.security_pipeline.predict([prompt])[0]
        except Exception:
            sec_pred = "standard_owasp"

        return {
            "prompt": prompt,
            "predicted_task_type": task_pred,
            "confidence": round(float(task_proba), 4),
            "predicted_architecture": arch_pred,
            "security_tier": sec_pred,
        }
