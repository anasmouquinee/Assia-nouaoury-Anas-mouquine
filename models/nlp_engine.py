"""Moteur d'analyse NLP et d'extraction sémantique pour le développement logiciel multi-agents.
Extrait dynamiquement les entités, attributs, schémas Pydantic et endpoints à partir de n'importe quel prompt.
"""
from __future__ import annotations

from difflib import SequenceMatcher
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
    # Outils & Mathématiques / Calculatrice
    "calcul": {
        "class_name": "Calcul",
        "slug": "calculatrice",
        "fields": [
            ("id", "int", "Identifiant unique du calcul"),
            ("expression", "str", "Expression arithmétique évaluée"),
            ("resultat", "float", "Résultat numérique obtenu"),
            ("operation", "str", "Opérateur principal (+, -, ×, ÷, ^)"),
            ("date_calcul", "str", "Horodatage UTC du calcul"),
        ]
    },
    "calculatrice": {
        "class_name": "Calcul",
        "slug": "calculatrice",
        "fields": [
            ("id", "int", "Identifiant unique du calcul"),
            ("expression", "str", "Expression arithmétique évaluée"),
            ("resultat", "float", "Résultat numérique obtenu"),
            ("operation", "str", "Opérateur principal (+, -, ×, ÷, ^)"),
            ("date_calcul", "str", "Horodatage UTC du calcul"),
        ]
    },
    # Productivité & Gestion de Tâches
    "tache": {
        "class_name": "Tache",
        "slug": "taches",
        "fields": [
            ("id", "int", "Identifiant unique de la tâche"),
            ("titre", "str", "Intitulé ou libellé"),
            ("description", "str", "Détails et critères de réalisation"),
            ("statut", "str", "Statut (a_faire, en_cours, terminee)"),
            ("priorite", "str", "Priorité (haute, moyenne, basse)"),
            ("date_creation", "str", "Date de création UTC"),
        ]
    },
    "todo": {
        "class_name": "Tache",
        "slug": "taches",
        "fields": [
            ("id", "int", "Identifiant unique de la tâche"),
            ("titre", "str", "Intitulé ou libellé"),
            ("description", "str", "Détails et critères de réalisation"),
            ("statut", "str", "Statut (a_faire, en_cours, terminee)"),
            ("priorite", "str", "Priorité (haute, moyenne, basse)"),
            ("date_creation", "str", "Date de création UTC"),
        ]
    },
    # Data Science, Datasets, Lignes & Fichiers
    "dataset": {
        "class_name": "Dataset",
        "slug": "datasets",
        "fields": [
            ("id", "int", "Identifiant unique du jeu de données"),
            ("nom_dataset", "str", "Nom du fichier ou jeu de données"),
            ("nombre_lignes", "int", "Nombre total de lignes / observations"),
            ("nombre_colonnes", "int", "Nombre de colonnes ou variables"),
            ("taille_ko", "float", "Taille du dataset en kilo-octets"),
            ("date_chargement", "str", "Date d'importation UTC"),
        ]
    },
    "ligne": {
        "class_name": "LigneDonnees",
        "slug": "lignes",
        "fields": [
            ("id", "int", "Index ou identifiant de ligne"),
            ("dataset_id", "int", "Référence vers le dataset parent"),
            ("numero_ligne", "int", "Numéro d'ordre de la ligne"),
            ("valeurs", "str", "Contenu brut ou texte de la ligne"),
            ("est_valide", "bool", "Statut de conformité de la ligne"),
        ]
    },
    "row": {
        "class_name": "LigneDonnees",
        "slug": "lignes",
        "fields": [
            ("id", "int", "Index ou identifiant de ligne"),
            ("dataset_id", "int", "Référence vers le dataset parent"),
            ("numero_ligne", "int", "Numéro d'ordre de la ligne"),
            ("valeurs", "str", "Contenu brut ou texte de la ligne"),
            ("est_valide", "bool", "Statut de conformité de la ligne"),
        ]
    },
    "line": {
        "class_name": "LigneDonnees",
        "slug": "lignes",
        "fields": [
            ("id", "int", "Index ou identifiant de ligne"),
            ("dataset_id", "int", "Référence vers le dataset parent"),
            ("numero_ligne", "int", "Numéro d'ordre de la ligne"),
            ("valeurs", "str", "Contenu brut ou texte de la ligne"),
            ("est_valide", "bool", "Statut de conformité de la ligne"),
        ]
    },
    "file": {
        "class_name": "FichierDonnees",
        "slug": "fichiers",
        "fields": [
            ("id", "int", "Identifiant du fichier"),
            ("nom_fichier", "str", "Nom du fichier source avec extension"),
            ("format_fichier", "str", "Format (CSV, JSON, Parquet, TXT)"),
            ("nombre_lignes_calculees", "int", "Total de lignes calculées"),
            ("date_upload", "str", "Horodatage de l'importation"),
        ]
    },
    "csv": {
        "class_name": "FichierCSV",
        "slug": "fichiers_csv",
        "fields": [
            ("id", "int", "Identifiant du fichier CSV"),
            ("nom_fichier", "str", "Nom du fichier CSV"),
            ("nombre_lignes", "int", "Total de lignes détectées"),
            ("separateur", "str", "Caractère séparateur (, ; tab)"),
            ("statut", "str", "Statut du traitement"),
        ]
    },
    # Algorithmes & Calculs
    "algorithme": {
        "class_name": "Algorithme",
        "slug": "algorithmes",
        "fields": [
            ("id", "int", "Identifiant du test d'exécution"),
            ("nom_algorithme", "str", "Nom de l'algorithme (ex: Quicksort, Bubble Sort)"),
            ("donnees_entree", "str", "Éléments d'entrée ou taille N"),
            ("resultat", "str", "Résultat calculé ou liste ordonnée"),
            ("temps_execution_ms", "float", "Temps d'exécution en millisecondes"),
            ("nombre_operations", "int", "Nombre de comparaisons / étapes"),
        ]
    },
    # Bases de données & Requêtes SQL
    "requete_sql": {
        "class_name": "RequeteSQL",
        "slug": "requetes_sql",
        "fields": [
            ("id", "int", "Numéro d'ordre de la requête"),
            ("sql_texte", "str", "Instruction SQL exécutée"),
            ("table_cible", "str", "Table relationnelle interrogée"),
            ("nombre_lignes_retournees", "int", "Total d'enregistrements retournés"),
            ("temps_ms", "float", "Temps d'exécution SQLite en ms"),
            ("statut", "str", "Statut d'exécution (SUCCES, ERREUR)"),
        ]
    },
    # Photographie, Carrousel & Galerie Multimédia
    "photo": {
        "class_name": "Photo",
        "slug": "photos",
        "fields": [
            ("id", "int", "Identifiant unique du cliché"),
            ("titre", "str", "Titre ou légende de la photographie"),
            ("url", "str", "URL de l'image (haute résolution)"),
            ("description", "str", "Description ou contexte de la scène"),
            ("auteur", "str", "Photographe ou source"),
            ("categorie", "str", "Thème (Nature, Architecture, Tech, Voyage)"),
        ]
    },
    "video": {
        "class_name": "Video",
        "slug": "videos",
        "fields": [
            ("id", "int", "Identifiant unique de la vidéo"),
            ("titre", "str", "Titre ou nom du média vidéo"),
            ("url", "str", "URL du flux vidéo ou extrait MP4"),
            ("description", "str", "Synopsis ou description du contenu"),
            ("duree_sec", "int", "Durée de la séquence en secondes"),
            ("auteur", "str", "Créateur ou chaîne vidéo"),
            ("categorie", "str", "Genre (Nature, Espace, Tech, Musique)"),
        ]
    },
    "carousel": {
        "class_name": "Photo",
        "slug": "photos",
        "fields": [
            ("id", "int", "Identifiant unique du cliché"),
            ("titre", "str", "Titre ou légende de la photographie"),
            ("url", "str", "URL de l'image (haute résolution)"),
            ("description", "str", "Description ou contexte de la scène"),
            ("auteur", "str", "Photographe ou source"),
            ("categorie", "str", "Thème (Nature, Architecture, Tech, Voyage)"),
        ]
    },
    # Météorologie & Dashboard Climatique
    "meteo": {
        "class_name": "PrevisionMeteo",
        "slug": "previsions_meteo",
        "fields": [
            ("id", "int", "Identifiant du relevé"),
            ("ville", "str", "Nom de la ville"),
            ("temperature", "float", "Température observée en °C"),
            ("condition", "str", "Condition météo (Ensoleillé, Pluvieux, Nuageux, Orageux)"),
            ("humidite", "int", "Taux d'humidité relative en %"),
            ("vent_kmh", "float", "Vitesse du vent en km/h"),
            ("date", "str", "Date ou échéance de la prévision"),
        ]
    },
    # Productivité, Minuteur Focus & Pomodoro
    "pomodoro": {
        "class_name": "SessionPomodoro",
        "slug": "sessions_pomodoro",
        "fields": [
            ("id", "int", "Numéro de la session"),
            ("nom_tache", "str", "Tâche ciblée pour la session de travail"),
            ("type_cycle", "str", "Cycle (Travail 25m, Pause courte 5m, Pause longue 15m)"),
            ("duree_minutes", "int", "Durée programmée en minutes"),
            ("statut", "str", "État (En cours, Validée, Interrompue)"),
            ("date_heure", "str", "Horodatage de démarrage"),
        ]
    },
    # Commerce Électronique, Boutique & Catalogue avec Panier
    "produit_catalogue": {
        "class_name": "ProduitCatalogue",
        "slug": "produits",
        "fields": [
            ("id", "int", "Identifiant unique du produit"),
            ("nom", "str", "Nom commercial de l'article"),
            ("prix", "float", "Prix de vente unitaire en euros"),
            ("categorie", "str", "Rayon (Tech, Mode, Maison, Lifestyle)"),
            ("note", "float", "Note moyenne des utilisateurs sur 5"),
            ("image_url", "str", "Visuel haute qualité de l'article"),
            ("en_stock", "bool", "Disponibilité immédiate en stock"),
        ]
    },
    # Quiz Interactif & Évaluation de Connaissances
    "quiz_question": {
        "class_name": "QuestionQuiz",
        "slug": "questions_quiz",
        "fields": [
            ("id", "int", "Numéro de question"),
            ("question", "str", "Intitulé de la question posée"),
            ("options", "str", "Options possibles séparées par des virgules"),
            ("bonne_reponse", "str", "Intitulé exact de la réponse correcte"),
            ("explication", "str", "Détail didactique de la réponse"),
            ("points", "int", "Points attribués en cas de succès"),
        ]
    },
    # Finances, Budget & Dépenses
    "depense": {
        "class_name": "Depense",
        "slug": "depenses",
        "fields": [
            ("id", "int", "Identifiant de la transaction"),
            ("titre", "str", "Libellé de la dépense"),
            ("montant", "float", "Montant en euros"),
            ("categorie", "str", "Catégorie (Logement, Services, Alimentation, Loisirs)"),
            ("type_mouvement", "str", "Sens (debit, credit)"),
            ("date_operation", "str", "Date de l'opération"),
        ]
    },
    "budget": {
        "class_name": "Depense",
        "slug": "depenses",
        "fields": [
            ("id", "int", "Identifiant de la transaction"),
            ("titre", "str", "Libellé de la dépense"),
            ("montant", "float", "Montant en euros"),
            ("categorie", "str", "Catégorie (Logement, Services, Alimentation, Loisirs)"),
            ("type_mouvement", "str", "Sens (debit, credit)"),
            ("date_operation", "str", "Date de l'opération"),
        ]
    },
    # Documentation, Notes & Markdown
    "note_document": {
        "class_name": "NoteDocument",
        "slug": "notes",
        "fields": [
            ("id", "int", "Identifiant du document"),
            ("titre", "str", "Titre du document"),
            ("contenu_markdown", "str", "Contenu au format Markdown"),
            ("categorie", "str", "Dossier ou étiquette"),
            ("statut", "str", "Statut (brouillon, publie, archive)"),
            ("date_creation", "str", "Date de modification"),
        ]
    },
    # Habitudes & Productivité Personnelle
    "habitude": {
        "class_name": "Habitude",
        "slug": "habitudes",
        "fields": [
            ("id", "int", "Identifiant de l'habitude"),
            ("titre", "str", "Nom de l'habitude"),
            ("frequence", "str", "Fréquence (quotidien, hebdomadaire)"),
            ("serie_actuelle", "int", "Série de jours consécutifs (streak)"),
            ("statut_jour", "str", "Statut du jour (fait, a_faire)"),
            ("date_creation", "str", "Date de début"),
        ]
    },
    # Recrutement & Ressources Humaines
    "candidature": {
        "class_name": "Candidature",
        "slug": "candidatures",
        "fields": [
            ("id", "int", "Identifiant du candidat"),
            ("nom_candidat", "str", "Nom complet"),
            ("poste", "str", "Poste visé"),
            ("email", "str", "Adresse email"),
            ("statut", "str", "Étape (reçu, entretien, offre, refus)"),
            ("date_postulation", "str", "Date de candidature"),
        ]
    },
    # Boulangerie, Pâtisserie & Artisanat Alimentaire
    "boulangerie": {
        "class_name": "ProduitBoulangerie",
        "slug": "produits_boulangerie",
        "fields": [
            ("id", "int", "Identifiant de la création"),
            ("designation", "str", "Nom du produit artisanal"),
            ("rayon", "str", "Rayon (Pain & Baguette, Viennoiserie, Pâtisserie Fine, Salé)"),
            ("prix", "float", "Prix unitaire TTC (€)"),
            ("bio_label", "bool", "Certifié Bio ou Label Rouge"),
            ("disponible", "bool", "Disponible en magasin aujourd'hui"),
        ]
    },
    # Pharmacie & Produits de Santé
    "pharmacie": {
        "class_name": "Medicament",
        "slug": "medicaments",
        "fields": [
            ("id", "int", "Identifiant du médicament"),
            ("nom", "str", "Dénomination du produit de santé"),
            ("forme_dosage", "str", "Forme et dosage (gélules, sirop, comprimés)"),
            ("prix", "float", "Prix public TTC (€)"),
            ("sur_ordonnance", "bool", "Délivrance sur ordonnance médicale"),
            ("quantite_stock", "int", "Unités disponibles en réserve"),
        ]
    },
    # Garage & Atelier Mécanique
    "garage": {
        "class_name": "InterventionMecanique",
        "slug": "interventions",
        "fields": [
            ("id", "int", "Numéro d'intervention"),
            ("immatriculation", "str", "Immatriculation et modèle du véhicule"),
            ("type_travaux", "str", "Nature des travaux (Entretien, Freinage, Diagnostic, Distribution)"),
            ("montant_estime", "float", "Devis prévisionnel TTC (€)"),
            ("statut", "str", "Avancement (Pris en charge, En cours, Prêt pour restitution)"),
            ("date_depot", "str", "Date de réception du véhicule"),
        ]
    },
    # Immobilier & Gestion Locative
    "immobilier": {
        "class_name": "BienImmobilier",
        "slug": "biens_immobiliers",
        "fields": [
            ("id", "int", "Référence du bien immobilier"),
            ("titre", "str", "Titre de l'annonce ou désignation"),
            ("type_bien", "str", "Type (Appartement, Maison, Studio, Villa)"),
            ("surface_m2", "float", "Surface habitable en mètres carrés"),
            ("prix_ou_loyer", "float", "Prix de vente ou loyer mensuel (€)"),
            ("statut", "str", "Disponibilité (Disponible, Sous compromis, Loué)"),
        ]
    },
    # Services Juridiques & Avocats
    "avocat": {
        "class_name": "DossierJuridique",
        "slug": "dossiers_juridiques",
        "fields": [
            ("id", "int", "Numéro de dossier cabinet"),
            ("reference", "str", "Intitulé ou référence de l'affaire"),
            ("client_nom", "str", "Nom de l'entreprise ou du client"),
            ("branche_droit", "str", "Branche du droit (Affaires, Travail, Immobilier, Pénal)"),
            ("statut", "str", "État d'avancement (Étude préliminaire, Pré-contentieux, Clôturé)"),
            ("date_ouverture", "str", "Date d'ouverture du dossier"),
        ]
    },
    # Sport, Fitness & Salles de Musculation
    "fitness": {
        "class_name": "AbonnementFitness",
        "slug": "abonnements_fitness",
        "fields": [
            ("id", "int", "Identifiant de la formule"),
            ("titre", "str", "Nom du pass ou abonnement"),
            ("formule", "str", "Prestation (Cardio & Musculation, Coaching Privé, Cours Collectifs)"),
            ("prix_mensuel", "float", "Tarif mensuel sans engagement (€)"),
            ("acces_illimite", "bool", "Accès 7j/7 avec espace bien-être"),
            ("statut", "str", "Disponibilité (Actif, En promotion, Places limitées)"),
        ]
    },
}


def normalize_text(text: str) -> str:
    """Normalise un texte en minuscules sans accents pour le matching."""
    text = unicodedata.normalize("NFKD", text).encode("ASCII", "ignore").decode("utf-8")
    return text.lower()


def has_word(text: str, keywords: List[str]) -> bool:
    """Vérifie la présence d'au moins un mot-clé avec frontière de mot stricte (\\b)
    pour les mots simples, évitant ainsi les faux positifs de sous-chaînes (ex: 'car' dans 'carousel', 'plat' dans 'plateforme').
    """
    for kw in keywords:
        kw = kw.strip().lower()
        if not kw:
            continue
        if " " in kw or "-" in kw or "_" in kw:
            if kw in text:
                return True
        else:
            if re.search(rf"\b{re.escape(kw)}\b", text):
                return True
    return False


def is_dataset_analysis_request(prompt: str) -> bool:
    """Vérifie si la demande concerne le traitement, l'analyse, le nettoyage ou le comptage d'un dataset ou fichier CSV."""
    norm = normalize_text(prompt)

    # Si la demande concerne explicitement la conception d'une base SQL/SQLite relationnelle
    if is_sql_request(prompt) and not any(k in norm for k in ["dataset", "csv", "dataframe", "total of lines", "total of lignes", "comptage de lignes", "compteur de lignes"]):
        return False

    # Termes explicites de décompte de lignes ou dataset
    has_explicit_line_count = any(k in norm for k in [
        "total of lines", "total of lignes", "count lines", "counting lines", "compter les lignes",
        "compteur de lignes", "calculer le nombre de lignes", "calculer total of lignes", "nombre de lignes"
    ])
    if has_explicit_line_count:
        return True

    has_data = any(k in norm for k in [
        "dataset", "csv", "dataframe", "jeu de donnees", "jeux de donnees", "fichier", "file", "texte", "text", "lignes", "lines"
    ])
    has_calc = any(k in norm for k in [
        "lignes", "ligne", "lines", "line", "row", "rows", "total", "count", "counting",
        "calculer", "calculating", "nombre", "mots", "words", "caracteres", "characters",
        "analyser", "analyse", "nettoyer", "clean", "agregation", "aggregat"
    ])
    return has_data and has_calc


TASK_TYPE_TO_PROJ_TYPE: Dict[str, str] = {
    "DATASET_ANALYZER": "dataset_analyzer",
    "PHOTO_CAROUSEL": "carousel",
    "MEDIA_CAROUSEL": "carousel",
    "WEATHER_DASHBOARD": "weather",
    "COUNTDOWN_POMODORO": "pomodoro",
    "ECOMMERCE_CATALOG": "ecommerce",
    "QUIZ_APP": "quiz",
    "ALGO_COMPUTE": "algo_compute",
    "SQL_RELATIONAL": "sql_relational",
    "INTERACTIVE_CALCULATOR": "calculator",
    "INTERACTIVE_TODO": "todo",
    "WEB_SHOWCASE": "website",
    "REST_API_CRUD": "api",
}


def is_algo_request(prompt: str) -> bool:
    """Vérifie si la demande concerne explicitement un algorithme (sans hijacker 'sort'/'prime'/'graph' isolés)."""
    norm = normalize_text(prompt)
    if has_word(norm, ["dataset", "csv", "dataframe"]):
        return False

    unambiguous_algo_keywords = [
        "quicksort", "bubblesort", "bubble sort", "mergesort", "merge sort",
        "insertionsort", "insertion sort", "dijkstra", "fibonacci", "eratosthene",
        "sieve", "binary search", "recherche dichotomique", "factorielle", "factorial",
        "algorithme", "algorithm", "algorithms", "knapsack", "sac a dos",
        "levenshtein", "lru cache", "lfu cache", "avl", "topological sort",
        "tri topologique", "interval scheduling",
    ]
    if has_word(norm, unambiguous_algo_keywords):
        return True

    contextual_algo_phrases = [
        "prime numbers", "nombres premiers", "nombre premier",
        "sort a list", "sort array", "sorting algorithm", "algorithme de tri",
        "trier une liste", "trier un tableau", "plus court chemin", "shortest path",
        "directed graph", "weighted graph", "graphe oriente", "graphe pondere",
        "cycle detection", "detect cycles", "detecter les cycles",
    ]
    return has_word(norm, contextual_algo_phrases)


def is_sql_request(prompt: str) -> bool:
    """Vérifie si la demande concerne spécifiquement la conception relationnelle ou l'interrogation SQL/SQLite."""
    norm = normalize_text(prompt)
    if any(k in norm for k in ["portfolio", "vitrine", "showcase", "landing page"]):
        return False

    explicit_sql = [
        "requete sql", "requetes sql", "sql query", "sql queries", "query sqlite",
        "schema relationnel", "3nf", "3fn", "tables relationnelles", "select *",
        "console sql", "sql console", "sql studio", "explorateur sqlite",
        "interroger la base", "query database", "concevoir le schema",
        "schema sql", "sql schema", "relations complexes", "table explorer",
    ]
    if any(k in norm for k in explicit_sql):
        return True

    has_sql_word = any(re.search(rf"\b{k}\b", norm) for k in ["sql", "sqlite"])
    has_query_intent = has_word(
        norm,
        [
            "requete", "requetes", "query", "queries", "interroger", "select",
            "jointure", "jointures", "join", "joins", "group by", "schema",
            "schemas", "table relationnelle", "tables", "cles etrangeres",
            "foreign key", "foreign keys", "normalisee", "normalized",
        ],
    )
    has_rest_crud_intent = has_word(norm, ["api rest", "rest api", "crud", "endpoints"])
    if has_rest_crud_intent and not has_word(norm, ["schema", "3nf", "3fn", "console sql", "requete", "requetes"]):
        return False
    return has_sql_word and has_query_intent


def detect_project_type(prompt: str) -> str:
    """Détecte la typologie de logiciel demandée (utilisé uniquement comme repli si confiance ML < 0.55) :
    - 'dataset_analyzer' : Outil d'analyse / comptage de lignes de dataset
    - 'carousel'         : Carrousel photo / vidéo / galerie multimédia interactive
    - 'weather'          : Dashboard météo / prévisions climatiques interactives
    - 'pomodoro'         : Minuteur focus / chronomètre / cycle Pomodoro
    - 'ecommerce'        : Boutique en ligne / catalogue produits avec panier interactif
    - 'quiz'             : Application de quiz interactif / QCM avec score
    - 'website'          : Site web vitrine / showcase / portfolio / landing page
    - 'algo_compute'     : Algorithme Python pur (tri, recherche, calculs)
    - 'sql_relational'   : Explorateur relationnel SQLite & requêtes SQL
    - 'calculator'       : Outil de calcul arithmétique explicite (calculatrice pure)
    - 'todo'             : Gestionnaire de tâches / todo-list
    - 'api'              : Application Web interactive / API REST CRUD (par défaut)
    """
    if is_dataset_analysis_request(prompt):
        return "dataset_analyzer"

    norm = normalize_text(prompt)

    # 1. Carrousel média, photo, vidéo, slider, diaporama
    if has_word(norm, [
        "carousel", "carrousel", "slider", "diaporama", "photo gallery", "galerie photo",
        "galerie photos", "image carousel", "photo carousel", "image slider", "slideshow",
        "visionneuse photo", "image gallery", "video carousel", "video carrousel",
        "galerie video", "galerie videos", "video slider", "media carousel", "media gallery"
    ]) or (has_word(norm, ["carousel", "carrousel", "slider", "slideshow"]) and has_word(norm, ["video", "videos", "photo", "photos", "image", "images", "media"])):
        return "carousel"

    # 2. Météo & Dashboard climatique (sans hijacker le mot 'temperature' isolé)
    if has_word(norm, ["meteo", "weather", "forecast", "climat", "bulletin meteo", "prevision meteo", "previsions meteo"]) or (
        has_word(norm, ["temperature", "temperatures"]) and has_word(norm, ["ville", "city", "humidite", "humidity", "vent", "wind", "dashboard", "forecast"])
    ):
        return "weather"

    # 3. Quiz, QCM, test de connaissances, trivia, flashcards
    if has_word(norm, ["quiz", "qcm", "trivia", "questionnaire", "test de connaissances", "interro", "flashcard", "flashcards"]):
        return "quiz"

    # 4. E-Commerce explicite (sans hijacker 'boutique'/'store'/'shop' seuls)
    if has_word(norm, [
        "ecommerce", "e-commerce", "shopping", "shopping cart", "panier", "checkout",
        "boutique en ligne", "online shop", "online store", "magasin en ligne",
        "catalogue produit", "catalogue produits", "product catalog"
    ]) and not has_word(norm, ["dataset", "api rest", "rest api", "crud", "portfolio", "architecture"]):
        return "ecommerce"

    # 5. Pomodoro, minuteur focus, chronomètre
    if has_word(norm, ["pomodoro", "timer", "minuteur", "chronometre", "stopwatch", "focus timer", "compte a rebours", "countdown"]) and not has_word(norm, ["quiz", "qcm"]):
        return "pomodoro"

    # 6. Algorithme Python pur
    if is_algo_request(prompt):
        return "algo_compute"

    # 7. SQL / SQLite
    if is_sql_request(prompt):
        return "sql_relational"

    # 8. Calculatrice arithmétique, financière ou convertisseur d'unités / devises explicite
    if (
        has_word(norm, ["calculatrice", "calculator", "calculette", "arithmetique", "calcutrice", "calculateur"])
        or (has_word(norm, ["calcul", "calculate", "compute", "mensualite", "amortissement", "mortgage"]) and has_word(norm, ["pret", "loan", "mortgage", "imc", "bmi", "pourboire", "tip", "tva", "interet", "interest"]))
        or (has_word(norm, ["converter", "convertisseur"]) and has_word(norm, ["unit", "units", "unite", "unites", "currency", "currencies", "devise", "devises", "argent", "monnaie", "monnaies", "euro", "euros", "dollar", "dollars", "dirham", "dirhams", "temperature", "temperatures", "measurement", "metric", "imperial"]))
    ) and not has_word(norm, ["dataset", "lignes", "lines", "row", "etudiant", "student"]):
        return "calculator"

    # 9. Todo list / kanban
    if has_word(norm, ["todo", "todos", "todolist", "tache", "taches", "task", "tasks", "kanban", "checklist"]) and not has_word(norm, ["api rest", "rest api"]):
        return "todo"

    # 10. Site web vitrine, portfolio, landing page (seulement si pas de marqueur API/outil métier)
    has_explicit_showcase = has_word(norm, ["vitrine", "showcase", "portfolio", "landing page"])
    has_web_phrase = has_word(norm, ["site web", "site internet", "website", "web site"])
    has_functional_cue = has_word(norm, ["api", "crud", "fastapi", "rest", "player", "tracker", "database", "sqlite", "sql", "gestion", "management"])
    if has_explicit_showcase or (has_web_phrase and not has_functional_cue):
        return "website"

    return "api"


def extract_entities_from_prompt(
    prompt: str,
    task_type: Optional[str] = None,
    entity_hint: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Extrait dynamiquement les entités logicielles du prompt utilisateur (bilingue FR & EN)."""
    norm_prompt = normalize_text(prompt)
    proj_type = TASK_TYPE_TO_PROJ_TYPE.get(task_type.upper(), detect_project_type(prompt)) if task_type else detect_project_type(prompt)

    # 1. Traitement direct des typologies spécialisées
    if proj_type == "dataset_analyzer":
        return [KNOWN_ENTITY_PROFILES["dataset"], KNOWN_ENTITY_PROFILES["ligne"]]

    if proj_type == "carousel":
        if has_word(norm_prompt, ["video", "videos", "mp4", "streaming"]):
            return [KNOWN_ENTITY_PROFILES["video"]]
        return [KNOWN_ENTITY_PROFILES["photo"]]

    if proj_type == "weather":
        return [KNOWN_ENTITY_PROFILES["meteo"]]

    if proj_type == "pomodoro":
        return [KNOWN_ENTITY_PROFILES["pomodoro"]]

    if proj_type == "ecommerce":
        return [KNOWN_ENTITY_PROFILES["produit_catalogue"]]

    if proj_type == "quiz":
        return [KNOWN_ENTITY_PROFILES["quiz_question"]]

    if proj_type == "algo_compute":
        return [KNOWN_ENTITY_PROFILES["algorithme"]]

    if proj_type == "sql_relational":
        return [KNOWN_ENTITY_PROFILES["requete_sql"]]

    if proj_type == "calculator":
        return [KNOWN_ENTITY_PROFILES["calcul"]]

    if proj_type == "todo":
        return [KNOWN_ENTITY_PROFILES["tache"]]

    detected_entities: List[Dict[str, Any]] = []
    seen_slugs = set()

    # 2. Recherche parmi les profils métiers connus (avec gestion singulier/pluriel bilingue)
    for keyword, profile in KNOWN_ENTITY_PROFILES.items():
        if keyword in ["calcul", "calculatrice", "algorithme", "requete_sql"]:
            continue
        if keyword == "animal":
            pattern = r"\b(animal|animaux|animals|pet|pets)\b"
        elif keyword == "livre":
            pattern = r"\b(livre|livres|book|books)\b"
        elif keyword == "etudiant":
            pattern = r"\b(etudiant|etudiants|student|students)\b"
        elif keyword == "note":
            # Si c'est une prise de notes ou markdown, renvoyer note_document au lieu de la note d'examen
            if has_word(norm_prompt, ["taking", "markdown", "bloc", "memo", "notepad", "scratchpad", "carnet", "text", "notes"]) and not has_word(norm_prompt, ["etudiant", "student", "cours", "examen", "filiere"]):
                if "notes" not in seen_slugs:
                    detected_entities.append(KNOWN_ENTITY_PROFILES["note_document"])
                    seen_slugs.add("notes")
                continue
            pattern = r"\b(note|notes|grade|grades)\b"
        elif keyword in ["depense", "budget"]:
            pattern = r"\b(depense|depenses|expense|expenses|budget|budgets|transaction|transactions|finance|finances)\b"
        elif keyword == "habitude":
            pattern = r"\b(habitude|habitudes|habit|habits|streak|streaks|routine|routines)\b"
        elif keyword == "candidature":
            pattern = r"\b(candidat|candidats|candidature|candidatures|candidate|candidates|applicant|applicants|recrutement)\b"
        elif keyword == "boulangerie":
            pattern = r"\b(boulangerie|boulangeries|patisserie|patisseries|pain|croissant|croissants|boulanger|bakery)\b"
        elif keyword == "pharmacie":
            pattern = r"\b(pharmacie|pharmacies|medicament|medicaments|ordonnance|ordonnances|pharmacy)\b"
        elif keyword == "garage":
            pattern = r"\b(garage|garages|mecanique|reparation auto|car repair|atelier auto|atelier mecanique)\b"
        elif keyword == "immobilier":
            pattern = r"\b(immobilier|immobiliere|immobiliers|propriete|proprietes|appartement|appartements|maison|maisons|villa|villas|real estate|property|properties)\b"
        elif keyword == "avocat":
            pattern = r"\b(avocat|avocats|juridique|juridiques|cabinet avocat|droit|lawyer|lawyers|legal|barreau)\b"
        elif keyword == "fitness":
            pattern = r"\b(gym|gyms|fitness|musculation|salle de sport|workout|club de sport)\b"
        elif keyword == "produit":
            pattern = r"\b(produit|produits|product|products|item|items)\b"
        elif keyword == "dataset":
            pattern = r"\b(dataset|datasets|jeu de donnees|dataframe)\b"
        elif keyword in ["ligne", "line", "row"]:
            pattern = r"\b(ligne|lignes|line|lines|row|rows|record|records)\b"
        elif keyword in ["fichier", "file"]:
            pattern = r"\b(fichier|fichiers|file|files)\b"
        else:
            pattern = rf"\b{re.escape(keyword)}s?\b"

        if re.search(pattern, norm_prompt):
            if profile["slug"] not in seen_slugs:
                detected_entities.append(profile)
                seen_slugs.add(profile["slug"])

    # 2b. Recherche par similarité normalisée (tolérance aux fautes de frappe & indice Head 4)
    if not detected_entities:
        excluded_profile_keys = {"calcul", "calculatrice", "algorithme", "requete_sql", "ligne", "line", "row", "file", "csv", "dataset", "tache", "todo", "photo", "video", "carousel", "meteo", "pomodoro", "quiz_question"}
        tokens = re.findall(r"\b[a-z]{5,}\b", norm_prompt)
        best_key: Optional[str] = None
        best_ratio = 0.0
        for token in tokens:
            for key in KNOWN_ENTITY_PROFILES:
                if key in excluded_profile_keys:
                    continue
                ratio = SequenceMatcher(None, token, key).ratio()
                if ratio >= 0.84 and ratio > best_ratio:
                    best_ratio = ratio
                    best_key = key
        if best_key:
            prof = KNOWN_ENTITY_PROFILES[best_key]
            detected_entities.append(prof)
            seen_slugs.add(prof["slug"])
        elif entity_hint and entity_hint in KNOWN_ENTITY_PROFILES and entity_hint not in excluded_profile_keys:
            prof = KNOWN_ENTITY_PROFILES[entity_hint]
            detected_entities.append(prof)
            seen_slugs.add(prof["slug"])

    # 3. Si aucune entité spécifique n'est trouvée, extraire les noms significatifs bilingues
    if not detected_entities:
        stop_words = {
            # Verbes impératifs & conjugaisons français (NE DOIVENT JAMAIS devenir des entités CRUD)
            "fais", "fait", "faite", "faisez", "font", "faire", "creer", "cree", "creez", "genere",
            "generez", "concois", "concoit", "construis", "developpe", "developpez", "produis", "mets",
            "mettez", "ajoute", "ajoutez", "fournis", "ecris", "ecrit", "veux", "voudrais", "souhaite",
            "besoin", "cherche", "avoir", "etre", "peux", "pouvez", "presenter", "filtrer", "gerer",
            # Mots fonctionnels & prépositions français
            "pour", "avec", "dans", "cette", "leurs", "leur", "tous", "toutes", "tout", "toute",
            "notre", "votre", "mon", "ton", "son", "mes", "tes", "ses", "des", "les", "une",
            "vers", "sans", "chez", "comme", "aussi", "ainsi", "bien", "tres", "plus",
            # Verbes anglais
            "make", "makes", "making", "build", "builds", "building", "create", "creates", "creating",
            "develop", "develops", "developing", "design", "designs", "designing", "write", "writes",
            "writing", "code", "codes", "coding", "give", "gives", "giving", "want", "wants",
            "need", "needs", "provide", "provides", "setup", "manage", "managing", "management",
            "allow", "allows", "feature", "features", "include", "includes", "including", "keep",
            "look", "looks", "ensure", "store", "show", "showcasing", "study", "test", "tests",
            # Mots fonctionnels anglais
            "from", "that", "this", "each", "which", "have", "with", "using", "into", "some",
            "please", "could", "would", "should", "your", "their", "about", "called",
            # Meta-mots techniques, UI, frameworks et typos génériques
            "python", "fastapi", "flask", "react", "tailwind", "framer", "motion", "pydantic",
            "html", "css", "javascript", "typescript", "json", "rest", "api", "crud", "endpoints",
            "algorithm", "algorithms", "algo", "algos", "quicksort", "bubblesort",
            "mergesort", "sorting", "sort", "program", "tool", "tools", "app", "apps",
            "application", "applications", "website", "websites", "web", "site", "system", "systems",
            "systeme", "systemes", "script", "scripts", "query", "queries", "database", "databases",
            "sqlite", "sql", "calculating", "calculate", "calculator", "calculatrice", "calcutrice",
            "calcultrice", "calculette", "arithmetic", "count", "counting", "total", "lignes", "lines",
            "row", "rows", "column", "columns", "dataset", "datasets", "file", "files", "fichier",
            "fichiers", "dataframe", "todo", "todos", "todolist", "task", "tasks", "tache", "taches",
            "kanban", "checklist", "carousel", "carrousel", "slider", "sliders", "gallery",
            "galleries", "galerie", "galeries", "photo", "photos", "image", "images", "picture",
            "pictures", "diaporama", "slideshow", "service", "services", "backend", "frontend",
            "server", "framework", "package", "module", "plateforme", "platform", "platforms",
            "dashboard", "dashboards", "tableau", "tableaux", "projet", "projets", "project",
            "projects", "gestion", "suivi", "section", "sections", "hero", "grid", "masonry",
            "lightbox", "page", "pages", "landing", "vitrine", "showcase", "portfolio", "form",
            "forms", "contact", "maps", "google", "svg", "icon", "icons", "button", "buttons",
            "drag", "drop", "local", "storage", "about", "team", "bios", "firm", "studio",
            "agency", "agence", "boutique", "shop", "player", "data",
            # Préfixes & qualificatifs génériques
            "personal", "personnel", "personnelle", "daily", "quotidien", "quotidienne",
            "weekly", "monthly", "tracker", "tracking", "gestionnaire",
            "secure", "securise", "securisee", "interactive", "interactif",
            "online", "modern", "moderne", "smart", "intelligent", "simple", "complex", "complexe",
            "generator", "generateur", "checker", "filtre", "filter", "filters",
            "preview", "apercu", "manager", "portal", "portail", "board",
            "cool", "great", "best", "good", "full", "complete", "basic", "clean", "custom",
            "free", "real", "sample", "sleek", "minimal", "minimalist", "dark", "light", "theme",
            "responsive", "mobile", "desktop", "devices", "validation", "animations", "smooth",
            "high", "end", "new", "hey", "very", "fully", "optimized", "performance",
            "nomme", "nommee", "appele", "appelee", "intitule", "intitulee", "baptise", "baptisee",
            "named", "called", "titled", "branded",
        }
        brand_raw = extract_brand_name_from_prompt(prompt)
        if brand_raw:
            for bw in re.findall(r"[a-zA-Z0-9]+", normalize_text(brand_raw)):
                stop_words.add(bw.lower())

        # Tentative d'extraction par analyse prépositionnelle : après 'pour [cible]' ou 'for [cible]'
        # Avec frontières de mots strictes (\b) autour des articles pour ne jamais tronquer 'architecture' -> 'rchitecture'
        prep_match = re.search(
            r"\b(?:pour|for|dediee? a|dedicated to|gestion de|gestion des|management of|suivi de|suivi des)\s+"
            r"(?:(?:un|une|le|la|les|des|du|de la|de l'|a|an|the)\b\s+)?([a-zA-Z]{3,})",
            norm_prompt,
        )
        extracted_name = None
        if prep_match:
            candidate_target = prep_match.group(1).lower()
            if candidate_target not in stop_words and len(candidate_target) >= 3:
                extracted_name = candidate_target.capitalize()

        if not extracted_name:
            words = re.findall(r"\b[A-Za-z]{3,}\b", norm_prompt)
            valid_candidates = [w for w in words if w.lower() not in stop_words]
            if valid_candidates:
                # Préférer le premier nom significatif du domaine si disponible (ex: "flashcard study app" -> Flashcard)
                extracted_name = valid_candidates[0].capitalize()

        if extracted_name:
            detected_entities.append({
                "class_name": extracted_name,
                "slug": f"{extracted_name.lower()}s",
                "fields": [
                    ("id", "int", "Identifiant unique"),
                    ("titre", "str", "Titre ou libellé"),
                    ("description", "str", "Description détaillée"),
                    ("valeur", "str", "Valeur ou contenu"),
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


_BRAND_TRAILING_STOPWORDS = {
    "avec", "pour", "qui", "et", "dans", "sur", "de", "du", "des", "en", "au", "aux",
    "with", "for", "that", "which", "and", "in", "on", "featuring", "including", "showing",
}

_KNOWN_UPPER_ACRONYMS = {
    "ensi", "ensias", "emsi", "inpt", "iscae", "hec", "mit", "uir", "um6p",
    "epita", "esiea", "ensam", "insa", "iut", "bts", "soc", "essec", "edhec",
}


def extract_brand_name_from_prompt(prompt: str) -> Optional[str]:
    """Extrait un nom d'organisation, d'école ou de marque explicite (FR/EN)."""
    if not prompt or not prompt.strip():
        return None
    pattern = re.compile(
        r"\b(?:nomm[ée]e?|nomme|appel[ée]e?|appele|intitul[ée]e?|intitule|"
        r"baptis[ée]e?|baptise|named|called|titled)\s+"
        r"([\"'«»]?)([A-Za-zÀ-ÖØ-öø-ÿ0-9][A-Za-zÀ-ÖØ-öø-ÿ0-9&'’._-]*"
        r"(?:\s+[A-Za-zÀ-ÖØ-öø-ÿ0-9&'’._-]+){0,3})\1",
        flags=re.IGNORECASE,
    )
    match = pattern.search(prompt)
    if not match:
        return None

    raw_phrase = match.group(2).strip(" \t\r\n.,;:!?\"'«»")
    tokens: List[str] = []
    for tok in raw_phrase.split():
        cleaned_tok = tok.strip(".,;:!?\"'«»")
        if not cleaned_tok:
            continue
        if cleaned_tok.lower() in _BRAND_TRAILING_STOPWORDS:
            break
        tokens.append(cleaned_tok)

    if not tokens:
        return None

    formatted: List[str] = []
    for tok in tokens:
        low = tok.lower()
        if low in _KNOWN_UPPER_ACRONYMS or (tok.isupper() and len(tok) >= 2):
            formatted.append(tok.upper())
        elif any(ch.isupper() for ch in tok[1:]):
            formatted.append(tok)
        else:
            formatted.append(tok.capitalize())

    result = " ".join(formatted).strip()
    return result if len(result) >= 2 else None


def detect_domain_from_prompt(prompt: str) -> str:
    """Détecte le domaine d'application métier (bilingue FR & EN) avec frontières de mots strictes."""
    norm = normalize_text(prompt)
    if is_dataset_analysis_request(prompt):
        return "Data Science & Analyse de Données"
    if is_algo_request(prompt):
        return "Algorithmes & Calcul Haute Performance"
    if is_sql_request(prompt):
        return "Bases de Données Relationnelles & SQL"
    if has_word(norm, ["meteo", "weather", "forecast", "climat", "bulletin meteo", "prevision meteo", "previsions meteo"]) or (
        has_word(norm, ["temperature", "temperatures"]) and has_word(norm, ["ville", "city", "humidite", "humidity", "vent", "wind", "dashboard", "forecast"])
    ):
        return "Météorologie & Climat"
    if has_word(norm, ["quiz", "qcm", "trivia", "questionnaire", "test de connaissances", "interro", "flashcard", "flashcards"]):
        return "Éducation & Quiz Interactif"
    if has_word(norm, ["pomodoro", "timer", "minuteur", "chronometre", "stopwatch", "focus timer", "compte a rebours", "countdown"]) and not has_word(norm, ["quiz", "qcm"]):
        return "Productivité & Gestion du Temps"
    if has_word(norm, ["ecommerce", "e-commerce", "shopping", "shopping cart", "panier", "checkout", "boutique en ligne", "online shop", "online store", "catalogue produit", "product catalog"]) and not has_word(norm, ["api rest", "rest api"]):
        return "Commerce & Vente en Ligne"
    if (
        has_word(norm, ["calculatrice", "calculator", "calculette", "arithmetique", "calcutrice", "calculateur"])
        or (has_word(norm, ["calcul", "calculate", "compute", "mensualite", "amortissement", "mortgage"]) and has_word(norm, ["pret", "loan", "mortgage", "imc", "bmi", "pourboire", "tip", "tva", "interet", "interest"]))
        or (has_word(norm, ["converter", "convertisseur"]) and has_word(norm, ["unit", "units", "unite", "unites", "currency", "currencies", "devise", "devises", "argent", "monnaie", "monnaies", "euro", "euros", "dollar", "dollars", "dirham", "dirhams", "temperature", "temperatures", "measurement", "metric", "imperial"]))
    ) and not has_word(norm, ["dataset", "lignes", "lines", "row", "etudiant", "student"]):
        return "Calcul & Moteur Mathématique"
    if has_word(norm, ["todo", "todos", "todolist", "tache", "taches", "task", "tasks", "kanban", "checklist"]) and not has_word(norm, ["api rest", "rest api"]):
        return "Productivité & Gestion de Tâches"
    if has_word(norm, ["carousel", "carrousel", "slider", "diaporama", "photo", "photos", "gallery", "galerie", "image", "images", "picture", "pictures", "slideshow", "video", "videos", "media"]) and not has_word(norm, ["portfolio", "vitrine", "showcase", "architecture"]):
        return "Photographie & Médias Numériques"
    if has_word(norm, ["boulangerie", "boulangeries", "patisserie", "patisseries", "pain", "croissant", "boulanger", "bakery"]):
        return "Commerce & Artisanat Alimentaire"
    if has_word(norm, ["pharmacie", "pharmacies", "medicament", "medicaments", "ordonnance", "parapharmacie", "pharmacy"]):
        return "Santé & Pharmacie"
    if has_word(norm, ["garage", "garages", "mecanique", "reparation auto", "car repair", "atelier auto"]):
        return "Automobile & Réparation"
    if has_word(norm, ["immobilier", "immobiliere", "propriete", "appartement", "maison", "villa", "real estate", "property", "properties"]):
        return "Immobilier & Gestion Locative"
    if has_word(norm, ["avocat", "avocats", "juridique", "cabinet avocat", "droit", "lawyer", "legal", "barreau"]):
        return "Services Juridiques & Droit"
    if has_word(norm, ["gym", "fitness", "musculation", "salle de sport", "workout", "club de sport"]):
        return "Sport & Fitness"
    if has_word(norm, ["livre", "bibliotheque", "mediatheque", "emprunt", "adherent", "book", "library", "musee", "museum", "exposition"]):
        return "Culture & Gestion de Bibliothèque"
    if has_word(norm, ["animal", "animaux", "veterinaire", "consultation", "vaccin", "patient", "medical", "clinic", "clinique", "dentaire", "dentiste", "dental", "hopital", "hospital", "medecin", "doctor", "sante", "cardiologie"]):
        return "Santé & Soins Médicaux"
    if has_word(norm, ["budget", "finance", "finances", "expense", "expenses", "depense", "depenses", "wallet", "portefeuille", "argent", "money", "comptabilite", "tresorerie"]):
        return "Banque & Finances"
    if has_word(norm, ["markdown", "note taking", "prise de note", "prise de notes", "bloc-notes", "notepad", "scratchpad", "memo", "carnet"]):
        return "Productivité & Prise de Notes"
    if has_word(norm, ["habit", "habitude", "habitudes", "streak", "streaks", "routine"]):
        return "Santé, Sport & Habitudes"
    if has_word(norm, ["cybersecurite", "cybersecurity", "pentest", "infosec", "zero trust", "audit securite", "security audit", "ransomware", "soc"]) or (
        has_word(norm, ["password", "mot de passe", "passwords"]) and has_word(norm, ["password", "mot de passe", "authentification", "entropy", "generator", "coffre", "vault"])
    ):
        return "Cybersécurité & Authentification"
    if has_word(norm, ["etudiant", "filiere", "cours", "universite", "ecole", "school", "university", "college", "institut", "institute", "campus", "academie", "academy", "lycee", "faculte", "faculty", "student", "grades", "gpa", "formation", "formations"]) or (has_word(norm, ["note"]) and has_word(norm, ["etudiant", "student", "scolaire", "examen", "bulletin"])):
        return "Système d'Information Universitaire"
    if has_word(norm, ["produit", "stock", "inventaire", "commande", "ecommerce", "vente", "product", "inventory", "order"]):
        return "Commerce & Gestion de Stocks"
    if has_word(norm, ["chambre", "hotel", "reservation", "nuit", "room", "booking"]):
        return "Hôtellerie & Tourisme"
    if has_word(norm, ["plat", "restaurant", "recette", "cuisine", "food", "dish", "carte des mets", "cafe", "coffee", "coffee shop", "salon de the", "bistro", "brasserie", "traiteur", "catering"]):
        return "Restauration & Gastronomie"
    if has_word(norm, ["vehicule", "voiture", "flotte", "trajet", "car", "fleet", "vehicle", "transport"]):
        return "Transport & Gestion de Flotte"
    if has_word(norm, ["recrutement", "candidat", "candidats", "candidature", "candidatures", "rh", "entretien", "poste", "job", "candidate", "recruiting"]):
        return "Ressources Humaines & Recrutement"
    if has_word(norm, ["website", "site", "web", "vitrine", "portfolio", "landing"]):
        return "Web & Communication Digitale"
    return "Système d'Information Général"
