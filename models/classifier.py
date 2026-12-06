"""Module du modèle IA propre pour la classification sémantique, le domaine, les capacités et les entités.

Architecture Multi-Têtes (4 Heads) 100% autonome (Scikit-Learn + TF-IDF hybride) :
- Head 1 (`task_pipeline`)       : Routeur calibré des 12 archétypes (LR + CalibratedLinearSVC + ComplementNB)
- Head 2 (`domain_pipeline`)     : Classifieur calibré des ~30 domaines métier fins
- Head 3 (`capability_pipeline` & `security_pipeline`) : Capacités multi-labels (OneVsRest) + Sécurité OWASP bilingue
- Head 4 (`entity_matcher`)      : Matching sémantique par centroïdes TF-IDF Mots + Char N-Grams
"""
from __future__ import annotations

from collections import Counter
from typing import Any, Dict, List, Optional
import numpy as np
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import VotingClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.multiclass import OneVsRestClassifier
from sklearn.naive_bayes import ComplementNB
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.svm import LinearSVC

KNOWN_CAPABILITIES: List[str] = [
    "has_loan_amortization",
    "has_bmi_metrics",
    "has_unit_converter",
    "has_video_media",
    "has_sqlite_persistence",
    "has_auth_security",
    "has_charts",
    "has_kanban_board",
    "has_search_filter",
    "has_contact_form",
]

DEFAULT_ENTITY_LEXICON: Dict[str, Dict[str, str]] = {
    "livre": {"class_name": "Livre", "text": "livre livres book books bibliotheque mediatheque library emprunt ouvrage auteur isbn"},
    "emprunt": {"class_name": "Emprunt", "text": "emprunt emprunts loan loans borrowing restitution library"},
    "adherent": {"class_name": "Adherent", "text": "adherent adherents member members abonne cotisation"},
    "animal": {"class_name": "Animal", "text": "animal animaux animals vet veterinaire veterinary pet pets chien chat"},
    "consultation": {"class_name": "Consultation", "text": "consultation consultations patient medecin doctor medical clinic diagnostic"},
    "vaccin": {"class_name": "Vaccin", "text": "vaccin vaccins vaccine vaccines vaccination"},
    "etudiant": {"class_name": "Etudiant", "text": "etudiant etudiants student students universite university filiere grades gpa scolarite"},
    "note": {"class_name": "Note", "text": "note notes grade grades coefficient examen releve scolaire"},
    "cours": {"class_name": "Cours", "text": "cours course courses module ects enseignant"},
    "produit": {"class_name": "Produit", "text": "produit produits product products stock inventory inventaire entrepot warehouse rupture"},
    "commande": {"class_name": "Commande", "text": "commande commandes order orders livraison client"},
    "chambre": {"class_name": "Chambre", "text": "chambre chambres room rooms hotel reservation sejour nuit"},
    "reservation": {"class_name": "Reservation", "text": "reservation reservations booking salle sejour"},
    "plat": {"class_name": "Plat", "text": "plat plats dish dishes restaurant menu gastronomie cuisine recette"},
    "vehicule": {"class_name": "Vehicule", "text": "vehicule vehicules vehicle vehicles flotte fleet voiture kilometrage transport"},
    "depense": {"class_name": "Depense", "text": "depense depenses expense expenses budget finance banque banking transaction credit debit"},
    "note_document": {"class_name": "NoteDocument", "text": "markdown note notes bloc-notes scratchpad memo documentation carnet"},
    "habitude": {"class_name": "Habitude", "text": "habitude habitudes habit habits streak routine bien-etre"},
    "candidature": {"class_name": "Candidature", "text": "candidat candidats candidature candidatures candidate recruiting rh hr entretien"},
    "boulangerie": {"class_name": "ProduitBoulangerie", "text": "boulangerie boulangeries patisserie pain croissant bakery sourdough pastry"},
    "pharmacie": {"class_name": "Medicament", "text": "pharmacie pharmacies medicament medicaments pharmacy drugstore ordonnance prescription"},
    "garage": {"class_name": "InterventionMecanique", "text": "garage garages mecanique automobile car repair workshop diagnostic"},
    "immobilier": {"class_name": "BienImmobilier", "text": "immobilier immobiliere bien appartement maison villa real estate property rental bail"},
    "avocat": {"class_name": "DossierJuridique", "text": "avocat avocats juridique cabinet law firm lawyer legal barreau droit"},
    "fitness": {"class_name": "AbonnementFitness", "text": "fitness gym musculation salle de sport workout abonnement coaching"},
}


def _build_hybrid_feature_extractor(
    word_ngram: tuple[int, int] = (1, 3),
    char_ngram: tuple[int, int] = (3, 5),
    max_features: int = 25000,
    sublinear_tf: bool = True,
    min_df: int = 2,
) -> FeatureUnion:
    """Construit un extracteur de caractéristiques bi-granulaires (Mots + N-Grams de caractères)."""
    return FeatureUnion([
        ("word_features", TfidfVectorizer(
            analyzer="word",
            ngram_range=word_ngram,
            sublinear_tf=sublinear_tf,
            max_features=max_features,
            min_df=min_df,
            strip_accents="unicode",
            lowercase=True,
        )),
        ("char_features", TfidfVectorizer(
            analyzer="char_wb",
            ngram_range=char_ngram,
            sublinear_tf=sublinear_tf,
            max_features=max_features,
            min_df=min_df,
            strip_accents="unicode",
            lowercase=True,
        )),
    ])


def _build_calibrated_ensemble(
    c_param: float = 3.0,
    svc_cv: int = 3,
) -> VotingClassifier:
    """Construit un ensemble calibré (LR + CalibratedClassifierCV(LinearSVC) + ComplementNB)."""
    clf_lr = LogisticRegression(
        C=c_param,
        max_iter=800,
        class_weight="balanced",
        random_state=42,
    )
    estimators: List[tuple[str, Any]] = [("lr", clf_lr)]
    weights: List[float] = [2.0]

    if svc_cv >= 2:
        clf_svc = CalibratedClassifierCV(
            LinearSVC(C=1.5, class_weight="balanced", random_state=42),
            cv=svc_cv,
            method="sigmoid",
        )
        estimators.append(("svc", clf_svc))
        weights.append(2.0)

    clf_nb = ComplementNB(alpha=0.1)
    estimators.append(("nb", clf_nb))
    weights.append(1.0)

    return VotingClassifier(
        estimators=estimators,
        voting="soft",
        weights=weights,
    )


class EntityCentroidMatcher:
    """Head 4 : Matcher sémantique léger par similarité cosinus TF-IDF (tolérant aux fautes de frappe)."""

    def __init__(self, lexicon: Optional[Dict[str, Dict[str, str]]] = None):
        self.lexicon = lexicon or DEFAULT_ENTITY_LEXICON
        self.vectorizer = FeatureUnion([
            ("word", TfidfVectorizer(analyzer="word", ngram_range=(1, 2), strip_accents="unicode", lowercase=True)),
            ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), strip_accents="unicode", lowercase=True)),
        ])
        self.entity_keys: List[str] = []
        self.entity_classes: List[str] = []
        self.centroid_matrix: Optional[np.ndarray] = None

    def fit(self) -> "EntityCentroidMatcher":
        self.entity_keys = list(self.lexicon.keys())
        self.entity_classes = [self.lexicon[k]["class_name"] for k in self.entity_keys]
        docs = [self.lexicon[k]["text"] for k in self.entity_keys]
        if docs:
            self.centroid_matrix = self.vectorizer.fit_transform(docs)
        return self

    def match(self, prompt: str, threshold: float = 0.22) -> Optional[Dict[str, Any]]:
        if self.centroid_matrix is None or not self.entity_keys:
            return None
        vec = self.vectorizer.transform([prompt])
        sims = cosine_similarity(vec, self.centroid_matrix)[0]
        best_idx = int(np.argmax(sims))
        best_score = float(sims[best_idx])
        if best_score < threshold:
            return None
        return {
            "key": self.entity_keys[best_idx],
            "class_name": self.entity_classes[best_idx],
            "score": round(best_score, 4),
        }


class SoftwareClassifierModel:
    """Modèle d'apprentissage supervisé 4-têtes propre pour l'ingénierie logicielle Python & SQL."""

    def __init__(
        self,
        ngram_range: tuple[int, int] = (1, 3),
        sublinear_tf: bool = True,
        c_param: float = 3.0,
        max_features: int = 25000,
        min_df: int = 2,
    ):
        self.ngram_range = ngram_range
        self.sublinear_tf = sublinear_tf
        self.c_param = c_param
        self.max_features = max_features
        self.min_df = min_df

        # Head 1 : Classification calibrée de l'archétype logiciel (12 archétypes)
        self.task_pipeline = Pipeline([
            ("features", _build_hybrid_feature_extractor(
                word_ngram=self.ngram_range,
                char_ngram=(3, 5),
                max_features=self.max_features,
                sublinear_tf=self.sublinear_tf,
                min_df=self.min_df,
            )),
            ("ensemble", _build_calibrated_ensemble(c_param=self.c_param, svc_cv=3)),
        ])

        # Compatibilité : Pattern d'architecture technique
        self.arch_pipeline = Pipeline([
            ("features", _build_hybrid_feature_extractor(
                word_ngram=self.ngram_range,
                char_ngram=(3, 5),
                max_features=self.max_features,
                sublinear_tf=self.sublinear_tf,
                min_df=self.min_df,
            )),
            ("clf", LogisticRegression(
                random_state=42,
                max_iter=800,
                C=self.c_param,
                class_weight="balanced",
            )),
        ])

        # Head 2 : Classifieur calibré des domaines métier fins (~30 domaines)
        self.domain_pipeline = Pipeline([
            ("features", _build_hybrid_feature_extractor(
                word_ngram=(1, 3),
                char_ngram=(3, 5),
                max_features=20000,
                sublinear_tf=True,
                min_df=self.min_df,
            )),
            ("clf", VotingClassifier(
                estimators=[
                    ("lr", LogisticRegression(C=3.0, max_iter=800, class_weight="balanced", random_state=42)),
                    ("svc", CalibratedClassifierCV(LinearSVC(C=1.5, class_weight="balanced", random_state=42), cv=3, method="sigmoid")),
                ],
                voting="soft",
                weights=[1.5, 2.0],
            )),
        ])

        # Head 3a : Prédicteur multi-labels de capacités composables
        self.capability_binarizer = MultiLabelBinarizer(classes=KNOWN_CAPABILITIES)
        self.capability_pipeline = Pipeline([
            ("features", _build_hybrid_feature_extractor(
                word_ngram=(1, 2),
                char_ngram=(3, 5),
                max_features=18000,
                sublinear_tf=True,
                min_df=self.min_df,
            )),
            ("ovr", OneVsRestClassifier(
                LogisticRegression(C=3.0, max_iter=600, class_weight="balanced", random_state=42)
            )),
        ])
        self._has_capability_head: bool = False

        # Head 3b : Détection du niveau de risque de sécurité OWASP bilingue
        self.security_pipeline = Pipeline([
            ("features", _build_hybrid_feature_extractor(
                word_ngram=(1, 2),
                char_ngram=(3, 4),
                max_features=15000,
                sublinear_tf=True,
                min_df=1,
            )),
            ("clf", LogisticRegression(
                random_state=42,
                max_iter=600,
                C=2.5,
                class_weight="balanced",
            )),
        ])

        # Head 4 : Matcher sémantique d'entités métier
        self.entity_matcher = EntityCentroidMatcher().fit()

    def _adjust_min_df_if_small(self, n_samples: int) -> None:
        """Abaisse min_df à 1 automatiquement si fit() reçoit un tout petit jeu d'essai."""
        target_min_df = 1 if n_samples < 30 else self.min_df
        for pipe in (self.task_pipeline, self.arch_pipeline, self.domain_pipeline, self.capability_pipeline):
            feats = pipe.named_steps.get("features")
            if isinstance(feats, FeatureUnion):
                for _, trans in feats.transformer_list:
                    if hasattr(trans, "min_df"):
                        trans.min_df = target_min_df

    def fit(
        self,
        prompts: List[str],
        task_types: List[str],
        archs: List[str],
        sec_prompts: Optional[List[str]] = None,
        sec_labels: Optional[List[str]] = None,
        domains: Optional[List[str]] = None,
        capabilities: Optional[List[List[str]]] = None,
        sample_weight: Optional[List[float] | np.ndarray] = None,
        sec_sample_weight: Optional[List[float] | np.ndarray] = None,
    ) -> "SoftwareClassifierModel":
        """Entraîne les 4 têtes du modèle sur les données textuelles multi-sources."""
        n = len(prompts)
        self._adjust_min_df_if_small(n)
        sw = np.asarray(sample_weight, dtype=float) if sample_weight is not None else None

        # Adapter cv de LinearSVC si un petit dataset a < 3 occurrences par classe
        min_task_count = min(Counter(task_types).values()) if task_types else 0
        if min_task_count < 3:
            self.task_pipeline.set_params(
                ensemble=_build_calibrated_ensemble(c_param=self.c_param, svc_cv=2 if min_task_count >= 2 else 0)
            )

        if sw is not None:
            self.task_pipeline.fit(prompts, task_types, ensemble__sample_weight=sw)
            self.arch_pipeline.fit(prompts, archs, clf__sample_weight=sw)
        else:
            self.task_pipeline.fit(prompts, task_types)
            self.arch_pipeline.fit(prompts, archs)

        # Head 2 : Domaines métier fins
        effective_domains = domains if (domains and len(domains) == n) else task_types
        min_dom_count = min(Counter(effective_domains).values()) if effective_domains else 0
        if min_dom_count < 3:
            dom_cv = 2 if min_dom_count >= 2 else 0
            estimators: List[tuple[str, Any]] = [
                ("lr", LogisticRegression(C=3.0, max_iter=800, class_weight="balanced", random_state=42))
            ]
            weights = [1.5]
            if dom_cv >= 2:
                estimators.append(("svc", CalibratedClassifierCV(LinearSVC(C=1.5, class_weight="balanced", random_state=42), cv=dom_cv, method="sigmoid")))
                weights.append(2.0)
            self.domain_pipeline.set_params(clf=VotingClassifier(estimators=estimators, voting="soft", weights=weights))

        if sw is not None:
            self.domain_pipeline.fit(prompts, effective_domains, clf__sample_weight=sw)
        else:
            self.domain_pipeline.fit(prompts, effective_domains)

        # Head 3a : Capacités multi-labels
        if capabilities is not None and len(capabilities) == n:
            filtered_caps = [[c for c in row if c in KNOWN_CAPABILITIES] for row in capabilities]
            Y_caps = self.capability_binarizer.fit_transform(filtered_caps)
            if Y_caps.shape[1] > 0:
                self.capability_pipeline.fit(prompts, Y_caps)
                self._has_capability_head = True
        else:
            self._has_capability_head = False

        # Head 3b : Sécurité OWASP bilingue
        if sec_prompts and sec_labels:
            if sec_sample_weight is not None:
                self.security_pipeline.fit(sec_prompts, sec_labels, clf__sample_weight=np.asarray(sec_sample_weight, dtype=float))
            else:
                self.security_pipeline.fit(sec_prompts, sec_labels)
        else:
            dummy_sec = [
                "high_security_owasp" if any(k in p.lower() for k in ["jwt", "auth", "password", "mot de passe", "chiffre", "owasp", "token"]) else "standard_owasp"
                for p in prompts
            ]
            if len(set(dummy_sec)) < 2:
                dummy_sec = ["high_security_owasp" if "sql" in t.lower() else "standard_owasp" for t in task_types]
            if len(set(dummy_sec)) >= 2:
                self.security_pipeline.fit(prompts, dummy_sec)

        # Head 4 : Entity matcher
        self.entity_matcher.fit()
        return self

    def predict(self, prompt: str) -> Dict[str, Any]:
        """Prédit l'archétype, l'architecture, le domaine fin, les capacités, la sécurité et l'entité."""
        task_pred = self.task_pipeline.predict([prompt])[0]
        try:
            probas = self.task_pipeline.predict_proba([prompt])[0]
            task_proba = float(np.max(probas))
        except Exception:
            task_proba = 0.95

        arch_pred = self.arch_pipeline.predict([prompt])[0]

        # Head 2 : Domaine fin
        try:
            domain_pred = str(self.domain_pipeline.predict([prompt])[0])
            dom_probas = self.domain_pipeline.predict_proba([prompt])[0]
            domain_proba = float(np.max(dom_probas))
        except Exception:
            domain_pred = "Système d'Information Général"
            domain_proba = 0.0

        # Head 3a : Capacités multi-labels
        cap_list: List[str] = []
        cap_scores: Dict[str, float] = {}
        if self._has_capability_head:
            try:
                raw_scores = self.capability_pipeline.predict_proba([prompt])[0]
                for cap_name, score_val in zip(self.capability_binarizer.classes_, raw_scores):
                    score_f = round(float(score_val), 4)
                    cap_scores[str(cap_name)] = score_f
                    if score_f >= 0.50:
                        cap_list.append(str(cap_name))
            except Exception:
                pass

        # Head 3b : Sécurité OWASP
        try:
            sec_pred = str(self.security_pipeline.predict([prompt])[0])
            sec_probas = self.security_pipeline.predict_proba([prompt])[0]
            sec_proba = float(np.max(sec_probas))
        except Exception:
            sec_pred = "standard_owasp"
            sec_proba = 0.85

        # Head 4 : Entité apprise
        entity_hint = self.entity_matcher.match(prompt)

        return {
            "prompt": prompt,
            "predicted_task_type": str(task_pred),
            "confidence": round(task_proba, 4),
            "predicted_architecture": str(arch_pred),
            "predicted_domain": domain_pred,
            "domain_confidence": round(domain_proba, 4),
            "predicted_capabilities": cap_list,
            "capability_scores": cap_scores,
            "security_tier": sec_pred,
            "security_confidence": round(sec_proba, 4),
            "predicted_entity_hint": entity_hint,
        }
