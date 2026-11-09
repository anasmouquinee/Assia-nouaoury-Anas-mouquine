"""Moteur d'analyse NLP et d'extraction sémantique pour le développement logiciel multi-agents.
Extrait dynamiquement les entités, attributs, schémas Pydantic et endpoints à partir de n'importe quel prompt.
"""
from __future__ import annotations

import re
import unicodedata
from typing import Any, Dict, List, Optional, Tuple


# Dictionnaire de profils types d'entités avec attributs intelligents
KNOWN_ENTITY_PROFILES: Dict[str, Dict[str, Any]] = {
    # Culture / Bibliothèque
    "livre": {
        "class_name": "Livre",
        "slug": "livres",
        "fields": [
            ("id", "int", "Identifiant unique du livre"),
            ("titre", "str", "Titre de l'ouvrage"),
            ("auteur", "str", "Nom de l'auteur"),
            ("isbn", "str", "Numéro ISBN"),
            ("annee_publication", "int", "Année de parution"),
            ("disponible", "bool", "Statut de disponibilité pour le prêt"),
        ]
    },
    "emprunt": {
        "class_name": "Emprunt",
        "slug": "emprunts",
        "fields": [
            ("id", "int", "Identifiant de l'emprunt"),
            ("livre_id", "int", "Identifiant du livre emprunté"),
            ("adherent_id", "int", "Identifiant de l'adhérent"),
            ("date_emprunt", "str", "Date de début de l'emprunt"),
            ("date_retour_prevue", "str", "Date limite de restitution"),
            ("statut", "str", "Statut (en_cours, retourne, en_retard)"),
        ]
    },
    "adherent": {
        "class_name": "Adherent",
        "slug": "adherents",
        "fields": [
            ("id", "int", "Numéro de membre"),
            ("nom", "str", "Nom et prénom"),
            ("email", "str", "Adresse email"),
            ("telephone", "str", "Numéro de téléphone"),
            ("cotisation_a_jour", "bool", "Statut d'adhésion"),
        ]
    },
    # Santé / Clinique / Vétérinaire
    "animal": {
        "class_name": "Animal",
        "slug": "animaux",
        "fields": [
            ("id", "int", "Identifiant de l'animal"),
            ("nom", "str", "Nom de l'animal"),
            ("espece", "str", "Espèce (chien, chat, oiseau, etc.)"),
            ("race", "str", "Race de l'animal"),
            ("age", "int", "Âge en années"),
            ("proprietaire", "str", "Nom du propriétaire"),
        ]
    },
    "consultation": {
        "class_name": "Consultation",
        "slug": "consultations",
        "fields": [
            ("id", "int", "Identifiant de consultation"),
            ("animal_ou_patient", "str", "Patient ou animal concerné"),
            ("praticien", "str", "Médecin ou vétérinaire"),
            ("diagnostic", "str", "Synthèse du diagnostic médical"),
            ("traitement", "str", "Prescription ou traitement recommandé"),
            ("tarif", "float", "Montant facturé en euros"),
        ]
    },
    "vaccin": {
        "class_name": "Vaccin",
        "slug": "vaccins",
        "fields": [
            ("id", "int", "Identifiant du vaccin"),
            ("nom_vaccin", "str", "Nom du vaccin administré"),
            ("date_administration", "str", "Date d'injection"),
            ("date_rappel", "str", "Date du prochain rappel"),
        ]
    },
    # Université / Formation
    "etudiant": {
        "class_name": "Etudiant",
        "slug": "etudiants",
        "fields": [
            ("id", "int", "Numéro étudiant matricule"),
            ("nom", "str", "Nom complet de l'étudiant"),
            ("filiere", "str", "Filière ou parcours d'études"),
            ("annee_promotion", "int", "Année de promotion"),
            ("email", "str", "Email académique"),
        ]
    },
    "note": {
        "class_name": "Note",
        "slug": "notes",
        "fields": [
            ("id", "int", "Identifiant de la note"),
            ("etudiant_id", "int", "Matricule de l'étudiant"),
            ("matiere", "str", "Intitulé du module"),
            ("valeur", "float", "Note sur 20"),
            ("coefficient", "float", "Pondération du module"),
        ]
    },
    "cours": {
        "class_name": "Cours",
        "slug": "cours",
        "fields": [
            ("id", "int", "Code du cours"),
            ("intitule", "str", "Titre de l'enseignement"),
            ("enseignant", "str", "Responsable pédagogique"),
            ("credits_ects", "int", "Nombre de crédits ECTS"),
        ]
    },
    # E-Commerce & Logistique
    "produit": {
        "class_name": "Produit",
        "slug": "produits",
        "fields": [
            ("id", "int", "Identifiant référence produit"),
            ("designation", "str", "Nom commercial du produit"),
            ("categorie", "str", "Rayon ou catégorie"),
            ("prix_unitaire", "float", "Prix unitaire HT"),
            ("quantite_stock", "int", "Unités disponibles en stock"),
            ("seuil_alerte", "int", "Seuil d'alerte de réapprovisionnement"),
        ]
    },
    "commande": {
        "class_name": "Commande",
        "slug": "commandes",
        "fields": [
            ("id", "int", "Numéro de commande"),
            ("client_nom", "str", "Nom du client"),
            ("total_ttc", "float", "Montant total TTC"),
            ("statut", "str", "Statut (en_attente, expediee, livree)"),
            ("date_commande", "str", "Date de passage de commande"),
        ]
    },
    # Tourisme / Hôtellerie
    "chambre": {
        "class_name": "Chambre",
        "slug": "chambres",
        "fields": [
            ("id", "int", "Numéro de chambre"),
            ("type_chambre", "str", "Catégorie (Simple, Double, Suite)"),
            ("capacite_personnes", "int", "Nombre maximal de personnes"),
            ("prix_nuit", "float", "Tarif par nuitée"),
            ("disponible", "bool", "Disponibilité actuelle"),
        ]
    },
    "reservation": {
        "class_name": "Reservation",
        "slug": "reservations",
        "fields": [
            ("id", "int", "Numéro de réservation"),
            ("client_nom", "str", "Nom du client réservataire"),
            ("ressource_nom", "str", "Chambre ou salle réservée"),
            ("date_arrivee", "str", "Date d'arrivée / début"),
            ("date_depart", "str", "Date de départ / fin"),
            ("statut", "str", "Statut (confirmee, annulee)"),
        ]
    },
    # Restaurant / Gastronomie
    "plat": {
        "class_name": "Plat",
        "slug": "plats",
        "fields": [
            ("id", "int", "Identifiant du plat"),
            ("nom", "str", "Intitulé du plat"),
            ("categorie", "str", "Type (Entrée, Plat, Dessert, Boisson)"),
            ("description", "str", "Ingrédients et description"),
            ("prix", "float", "Prix en euros"),
            ("vegetarien", "bool", "Option végétarienne"),
        ]
    },
    # Transport / Flotte
    "vehicule": {
        "class_name": "Vehicule",
        "slug": "vehicules",
        "fields": [
            ("id", "int", "Identifiant du véhicule"),
            ("immatriculation", "str", "Plaque d'immatriculation"),
            ("marque_modele", "str", "Marque et modèle"),
            ("kilometrage", "int", "Kilométrage actuel"),
            ("statut", "str", "Disponibilité (disponible, en_mission, maintenance)"),
        ]
    },
}


def normalize_text(text: str) -> str:
    """Normalise un texte en minuscules sans accents pour le matching."""
    text = unicodedata.normalize("NFKD", text).encode("ASCII", "ignore").decode("utf-8")
    return text.lower()


def extract_entities_from_prompt(prompt: str) -> List[Dict[str, Any]]:
    """Extrait dynamiquement les entités logicielles du prompt utilisateur."""
    norm_prompt = normalize_text(prompt)
    detected_entities: List[Dict[str, Any]] = []
    seen_slugs = set()

    # 1. Recherche parmi les profils métiers connus
    for keyword, profile in KNOWN_ENTITY_PROFILES.items():
        # Match singulier ou pluriel régulier et irrégulier
        if keyword == "animal":
            pattern = r"\b(animal|animaux)\b"
        else:
            pattern = rf"\b{re.escape(keyword)}s?\b"
        if re.search(pattern, norm_prompt):
            if profile["slug"] not in seen_slugs:
                detected_entities.append(profile)
                seen_slugs.add(profile["slug"])

    # 2. Si aucune entité spécifique n'est trouvée, extraire les noms significatifs
    if not detected_entities:
        words = re.findall(r"\b[A-Za-z]{4,}\b", norm_prompt)
        stop_words = {
            "creer", "faire", "gestion", "application", "systeme", "avec", "pour", "dans",
            "cette", "leurs", "tous", "toutes", "tout", "afficher", "ajouter", "supprimer",
            "modifier", "api", "rest", "fastapi", "modele", "site", "web", "vitrine"
        }
        candidates = [w for w in words if w not in stop_words]
        
        if candidates:
            # Créer une entité sur-mesure basée sur le premier candidat
            raw_name = candidates[0].capitalize()
            detected_entities.append({
                "class_name": raw_name,
                "slug": f"{raw_name.lower()}s",
                "fields": [
                    ("id", "int", "Identifiant unique"),
                    ("titre", "str", "Titre ou libellé"),
                    ("description", "str", "Description détaillée"),
                    ("statut", "str", "Statut (actif, termine, en_attente)"),
                    ("date_creation", "str", "Date de création UTC"),
                ]
            })

    # Si toujours rien, repli par défaut sur 'Item'
    if not detected_entities:
        detected_entities.append({
            "class_name": "Item",
            "slug": "items",
            "fields": [
                ("id", "int", "Identifiant unique"),
                ("titre", "str", "Titre ou désignation"),
                ("description", "str", "Description générale"),
                ("statut", "str", "Statut de l'élément"),
                ("date_creation", "str", "Date de création"),
            ]
        })

    return detected_entities


def detect_domain_from_prompt(prompt: str) -> str:
    """Détecte le domaine d'application métier."""
    norm = normalize_text(prompt)
    if any(k in norm for k in ["livre", "bibliotheque", "emprunt", "adherent"]):
        return "Culture & Gestion de Bibliothèque"
    if any(k in norm for k in ["animal", "animaux", "veterinaire", "consultation", "vaccin", "patient", "medical"]):
        return "Santé & Soins Médicaux"
    if any(k in norm for k in ["etudiant", "filiere", "note", "cours", "universite", "ecole"]):
        return "Système d'Information Universitaire"
    if any(k in norm for k in ["produit", "stock", "inventaire", "commande", "ecommerce", "vente"]):
        return "Commerce & Gestion de Stocks"
    if any(k in norm for k in ["chambre", "hotel", "reservation", "nuit"]):
        return "Hôtellerie & Tourisme"
    if any(k in norm for k in ["plat", "restaurant", "menu", "carte"]):
        return "Restauration & Gastronomie"
    if any(k in norm for k in ["vehicule", "voiture", "flotte", "trajet"]):
        return "Transport & Gestion de Flotte"
    if any(k in norm for k in ["recrutement", "candidat", "rh", "entretien", "poste"]):
        return "Ressources Humaines"
    if any(k in norm for k in ["website", "site", "web", "vitrine", "portfolio", "landing"]):
        return "Web & Communication Digitale"
    return "Système d'Information Général"
