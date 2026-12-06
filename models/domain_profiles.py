"""Profils de domaines métier, schémas relationnels 3NF, requêtes prédéfinies et générateurs de graines (seeds).
Fournit des données riches, réalistes et prêtes à l'emploi pour que chaque logiciel généré 'fasse le travail' immédiatement.
"""
from __future__ import annotations

import unicodedata
from typing import Any, Dict, List, Optional, Tuple


def _normalize(text: str) -> str:
    return unicodedata.normalize("NFKD", text).encode("ASCII", "ignore").decode("utf-8").lower()


def get_domain_sql_profile(domain: str, entities: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
    """Retourne le schéma DDL 3NF SQLite, les graines d'initialisation et les requêtes prédéfinies adaptées au domaine."""
    norm = _normalize(domain)
    
    # 1. Culture & Gestion de Bibliothèque / Livres
    if any(k in norm for k in ["bibliotheque", "livre", "library", "book", "culture", "emprunt"]):
        return {
            "primary_table": "livres",
            "tables": {
                "livres": """CREATE TABLE IF NOT EXISTS livres (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    titre TEXT NOT NULL,
                    auteur TEXT NOT NULL,
                    isbn TEXT UNIQUE NOT NULL,
                    annee INTEGER DEFAULT 2020,
                    disponible INTEGER DEFAULT 1
                );""",
                "adherents": """CREATE TABLE IF NOT EXISTS adherents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    cotisation_a_jour INTEGER DEFAULT 1
                );""",
                "emprunts": """CREATE TABLE IF NOT EXISTS emprunts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    livre_id INTEGER NOT NULL,
                    adherent_id INTEGER NOT NULL,
                    date_emprunt TEXT NOT NULL,
                    statut TEXT DEFAULT 'en_cours',
                    FOREIGN KEY (livre_id) REFERENCES livres(id),
                    FOREIGN KEY (adherent_id) REFERENCES adherents(id)
                );"""
            },
            "columns": {
                "livres": ["id", "titre", "auteur", "isbn", "annee", "disponible"],
                "adherents": ["id", "nom", "email", "cotisation_a_jour"],
                "emprunts": ["id", "livre_id", "adherent_id", "date_emprunt", "statut"]
            },
            "seeds": [
                ("livres", "INSERT INTO livres (titre, auteur, isbn, annee, disponible) VALUES (?, ?, ?, ?, ?)", [
                    ("Le Petit Prince", "Antoine de Saint-Exupery", "978-0156012195", 1943, 1),
                    ("1984", "George Orwell", "978-0451524935", 1949, 0),
                    ("L'Etranger", "Albert Camus", "978-2070360024", 1942, 1),
                    ("Clean Code", "Robert C. Martin", "978-0132350884", 2008, 1),
                    ("Design Patterns", "Gang of Four", "978-0201633610", 1994, 1)
                ]),
                ("adherents", "INSERT INTO adherents (nom, email, cotisation_a_jour) VALUES (?, ?, ?)", [
                    ("Amine Alami", "a.alami@bibliotech.ma", 1),
                    ("Sara Idrissi", "s.idrissi@bibliotech.ma", 1),
                    ("Karim Bennani", "k.bennani@bibliotech.ma", 0)
                ]),
                ("emprunts", "INSERT INTO emprunts (livre_id, adherent_id, date_emprunt, statut) VALUES (?, ?, ?, ?)", [
                    (2, 1, "2026-11-01", "en_cours"),
                    (1, 2, "2026-10-15", "retourne"),
                    (3, 3, "2026-11-05", "en_cours")
                ])
            ],
            "preset_queries": [
                {"label": "📚 Livres Disponibles", "sql": "SELECT * FROM livres WHERE disponible = 1;"},
                {"label": "🔗 Emprunts en cours (Jointure)", "sql": "SELECT l.titre, a.nom AS emprunteur, e.date_emprunt FROM emprunts e JOIN livres l ON e.livre_id = l.id JOIN adherents a ON e.adherent_id = a.id WHERE e.statut = 'en_cours';"},
                {"label": "👥 Adhérents Actifs", "sql": "SELECT * FROM adherents WHERE cotisation_a_jour = 1;"},
                {"label": "📊 Total Livres par Auteur", "sql": "SELECT auteur, COUNT(*) AS total_ouvrages FROM livres GROUP BY auteur;"}
            ]
        }

    # 2. Commerce & Gestion de Stocks / E-Commerce
    if any(k in norm for k in ["commerce", "stock", "inventaire", "produit", "vente", "store", "product", "order"]):
        return {
            "primary_table": "produits",
            "tables": {
                "categories": """CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom TEXT NOT NULL UNIQUE,
                    rayon TEXT NOT NULL
                );""",
                "produits": """CREATE TABLE IF NOT EXISTS produits (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    designation TEXT NOT NULL,
                    categorie_id INTEGER NOT NULL,
                    prix_unitaire REAL NOT NULL,
                    quantite_stock INTEGER NOT NULL,
                    seuil_alerte INTEGER DEFAULT 5,
                    FOREIGN KEY (categorie_id) REFERENCES categories(id)
                );""",
                "commandes": """CREATE TABLE IF NOT EXISTS commandes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    client_nom TEXT NOT NULL,
                    produit_id INTEGER NOT NULL,
                    quantite INTEGER NOT NULL,
                    total_ttc REAL NOT NULL,
                    statut TEXT DEFAULT 'en_attente',
                    FOREIGN KEY (produit_id) REFERENCES produits(id)
                );"""
            },
            "columns": {
                "categories": ["id", "nom", "rayon"],
                "produits": ["id", "designation", "categorie_id", "prix_unitaire", "quantite_stock", "seuil_alerte"],
                "commandes": ["id", "client_nom", "produit_id", "quantite", "total_ttc", "statut"]
            },
            "seeds": [
                ("categories", "INSERT INTO categories (nom, rayon) VALUES (?, ?)", [
                    ("Informatique", "High-Tech"),
                    ("Peripheriques", "Bureautique"),
                    ("Audio", "Multimedia")
                ]),
                ("produits", "INSERT INTO produits (designation, categorie_id, prix_unitaire, quantite_stock, seuil_alerte) VALUES (?, ?, ?, ?, ?)", [
                    ("PC Portable Dell XPS 15", 1, 1499.99, 12, 3),
                    ("Ecran 27 Pouces 4K UltraHD", 1, 349.50, 8, 2),
                    ("Clavier Mecanique RGB", 2, 89.90, 25, 5),
                    ("Souris Sans Fil Ergonomique", 2, 45.00, 3, 5),
                    ("Casque Reduction de Bruit", 3, 199.00, 15, 4)
                ]),
                ("commandes", "INSERT INTO commandes (client_nom, produit_id, quantite, total_ttc, statut) VALUES (?, ?, ?, ?, ?)", [
                    ("Cabinet Alpha", 1, 2, 2999.98, "livree"),
                    ("Societe Beta", 3, 5, 449.50, "en_attente"),
                    ("Dr. Larhlimi", 2, 1, 349.50, "expediee")
                ])
            ],
            "preset_queries": [
                {"label": "📦 Alertes Rupture de Stock", "sql": "SELECT * FROM produits WHERE quantite_stock <= seuil_alerte;"},
                {"label": "🔗 Produits & Catégories (Jointure)", "sql": "SELECT p.designation, c.nom AS categorie, p.prix_unitaire, p.quantite_stock FROM produits p JOIN categories c ON p.categorie_id = c.id ORDER BY p.prix_unitaire DESC;"},
                {"label": "💰 Valeur Totale du Stock (€)", "sql": "SELECT ROUND(SUM(prix_unitaire * quantite_stock), 2) AS valeur_stock_total_euros FROM produits;"},
                {"label": "📋 Commandes Récentes", "sql": "SELECT cmd.id, cmd.client_nom, p.designation, cmd.quantite, cmd.total_ttc, cmd.statut FROM commandes cmd JOIN produits p ON cmd.produit_id = p.id;"}
            ]
        }

    # 3. Santé & Soins Médicaux / Clinique
    if any(k in norm for k in ["sante", "soin", "medical", "clinic", "patient", "veterinaire"]):
        return {
            "primary_table": "patients",
            "tables": {
                "patients": """CREATE TABLE IF NOT EXISTS patients (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom TEXT NOT NULL,
                    date_naissance TEXT NOT NULL,
                    groupe_sanguin TEXT DEFAULT 'O+',
                    telephone TEXT NOT NULL
                );""",
                "medecins": """CREATE TABLE IF NOT EXISTS medecins (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom TEXT NOT NULL,
                    specialite TEXT NOT NULL,
                    bureau TEXT NOT NULL
                );""",
                "consultations": """CREATE TABLE IF NOT EXISTS consultations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id INTEGER NOT NULL,
                    medecin_id INTEGER NOT NULL,
                    date_consultation TEXT NOT NULL,
                    diagnostic TEXT NOT NULL,
                    tarif REAL DEFAULT 250.0,
                    FOREIGN KEY (patient_id) REFERENCES patients(id),
                    FOREIGN KEY (medecin_id) REFERENCES medecins(id)
                );"""
            },
            "columns": {
                "patients": ["id", "nom", "date_naissance", "groupe_sanguin", "telephone"],
                "medecins": ["id", "nom", "specialite", "bureau"],
                "consultations": ["id", "patient_id", "medecin_id", "date_consultation", "diagnostic", "tarif"]
            },
            "seeds": [
                ("patients", "INSERT INTO patients (nom, date_naissance, groupe_sanguin, telephone) VALUES (?, ?, ?, ?)", [
                    ("Youssef Mansouri", "1988-04-12", "A+", "+212 601-234567"),
                    ("Fatima Bennani", "1995-09-23", "O+", "+212 602-345678"),
                    ("Mehdi Alaoui", "1972-11-05", "B-", "+212 603-456789")
                ]),
                ("medecins", "INSERT INTO medecins (nom, specialite, bureau) VALUES (?, ?, ?)", [
                    ("Dr. Amrani", "Cardiologie", "Cabinet 101"),
                    ("Dr. Berrada", "Medecine Generale", "Cabinet 102"),
                    ("Dr. Chraibi", "Pediatrie", "Cabinet 103")
                ]),
                ("consultations", "INSERT INTO consultations (patient_id, medecin_id, date_consultation, diagnostic, tarif) VALUES (?, ?, ?, ?, ?)", [
                    (1, 1, "2026-11-10", "Bilan tension arterielle normal", 350.0),
                    (2, 2, "2026-11-11", "Consultation de routine - RAS", 250.0),
                    (3, 1, "2026-11-12", "Surveillance electrocardiogramme", 400.0)
                ])
            ],
            "preset_queries": [
                {"label": "🩺 Toutes les Consultations", "sql": "SELECT p.nom AS patient, m.nom AS medecin, m.specialite, c.date_consultation, c.diagnostic FROM consultations c JOIN patients p ON c.patient_id = p.id JOIN medecins m ON c.medecin_id = m.id;"},
                {"label": "👥 Patients Groupe Sanguin A+", "sql": "SELECT * FROM patients WHERE groupe_sanguin = 'A+';"},
                {"label": "📊 Chiffre d'Affaires par Médecin", "sql": "SELECT m.nom, COUNT(c.id) AS nb_consultations, SUM(c.tarif) AS total_recettes FROM medecins m LEFT JOIN consultations c ON m.id = c.medecin_id GROUP BY m.nom;"}
            ]
        }

    # 4. Ressources Humaines & Gestion d'Entreprise
    if any(k in norm for k in ["rh", "ressource", "humaine", "employe", "entreprise", "recrutement", "salaire", "employee"]):
        return {
            "primary_table": "employes",
            "tables": {
                "departements": """CREATE TABLE IF NOT EXISTS departements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom TEXT NOT NULL UNIQUE,
                    localisation TEXT NOT NULL
                );""",
                "employes": """CREATE TABLE IF NOT EXISTS employes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom TEXT NOT NULL,
                    poste TEXT NOT NULL,
                    departement_id INTEGER NOT NULL,
                    salaire_mensuel REAL NOT NULL,
                    date_embauche TEXT NOT NULL,
                    FOREIGN KEY (departement_id) REFERENCES departements(id)
                );"""
            },
            "columns": {
                "departements": ["id", "nom", "localisation"],
                "employes": ["id", "nom", "poste", "departement_id", "salaire_mensuel", "date_embauche"]
            },
            "seeds": [
                ("departements", "INSERT INTO departements (nom, localisation) VALUES (?, ?)", [
                    ("Recherche & Developpement", "Batiment A"),
                    ("Marketing & Ventes", "Batiment B"),
                    ("Ressources Humaines", "Batiment C")
                ]),
                ("employes", "INSERT INTO employes (nom, poste, departement_id, salaire_mensuel, date_embauche) VALUES (?, ?, ?, ?, ?)", [
                    ("Karim Tazi", "Lead Developer Python", 1, 28000.0, "2021-03-15"),
                    ("Salma Fassi", "Data Scientist", 1, 24000.0, "2022-06-01"),
                    ("Omar Benjelloun", "Chef de Projet Marketing", 2, 19500.0, "2020-01-10"),
                    ("Nadia Kabbaj", "Responsable Recrutement", 3, 18000.0, "2023-09-01"),
                    ("Zineb Chraibi", "Ingenieur Cloud DevOps", 1, 26000.0, "2022-11-15")
                ])
            ],
            "preset_queries": [
                {"label": "💼 Employés & Départements", "sql": "SELECT e.nom, e.poste, d.nom AS departement, e.salaire_mensuel FROM employes e JOIN departements d ON e.departement_id = d.id ORDER BY e.salaire_mensuel DESC;"},
                {"label": "📊 Masse Salariale par Département", "sql": "SELECT d.nom AS departement, COUNT(e.id) AS effectif, ROUND(AVG(e.salaire_mensuel), 2) AS salaire_moyen, SUM(e.salaire_mensuel) AS masse_salariale FROM departements d JOIN employes e ON d.id = e.departement_id GROUP BY d.nom;"},
                {"label": "⭐ Salaires Supérieurs à 20 000 DH", "sql": "SELECT * FROM employes WHERE salaire_mensuel >= 20000.0;"}
            ]
        }

    # 5. Par défaut : Système Universitaire / Enseignement
    return {
        "primary_table": "etudiants",
        "tables": {
            "etudiants": """CREATE TABLE IF NOT EXISTS etudiants (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL,
                filiere TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL
            );""",
            "cours": """CREATE TABLE IF NOT EXISTS cours (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                intitule TEXT NOT NULL,
                enseignant TEXT NOT NULL,
                credits_ects INTEGER DEFAULT 6
            );""",
            "notes": """CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                etudiant_id INTEGER NOT NULL,
                cours_id INTEGER NOT NULL,
                valeur REAL NOT NULL,
                FOREIGN KEY (etudiant_id) REFERENCES etudiants(id),
                FOREIGN KEY (cours_id) REFERENCES cours(id)
            );"""
        },
        "columns": {
            "etudiants": ["id", "nom", "filiere", "email"],
            "cours": ["id", "intitule", "enseignant", "credits_ects"],
            "notes": ["id", "etudiant_id", "cours_id", "valeur"]
        },
        "seeds": [
            ("etudiants", "INSERT INTO etudiants (nom, filiere, email) VALUES (?, ?, ?)", [
                ("Amine Alami", "Informatique", "a.alami@univ.ma"),
                ("Sara Idrissi", "Informatique", "s.idrissi@univ.ma"),
                ("Karim Bennani", "Mathematiques", "k.bennani@univ.ma"),
                ("Fatima Zahra", "Data Science", "f.zahra@univ.ma"),
                ("Omar Mansouri", "Data Science", "o.mansouri@univ.ma")
            ]),
            ("cours", "INSERT INTO cours (intitule, enseignant, credits_ects) VALUES (?, ?, ?)", [
                ("Algorithmique Avancee", "Prof. Larhlimi", 6),
                ("Bases de Donnees Relationnelles", "Prof. Berrada", 6),
                ("Machine Learning & IA", "Prof. Bennani", 6),
                ("Statistiques & Probabilites", "Prof. Amrani", 4)
            ]),
            ("notes", "INSERT INTO notes (etudiant_id, cours_id, valeur) VALUES (?, ?, ?)", [
                (1, 1, 17.5), (1, 2, 16.0), (1, 3, 18.0),
                (2, 1, 14.5), (2, 2, 15.0), (2, 3, 16.5),
                (3, 1, 13.0), (3, 4, 19.0),
                (4, 1, 18.5), (4, 3, 19.5), (4, 2, 17.0),
                (5, 1, 15.0), (5, 2, 14.0), (5, 3, 15.5)
            ])
        ],
        "preset_queries": [
            {"label": "👨‍🎓 Étudiants Informatique", "sql": "SELECT * FROM etudiants WHERE filiere = 'Informatique';"},
            {"label": "🔗 Jointure Complète (Notes)", "sql": "SELECT e.nom, c.intitule, n.valeur FROM notes n JOIN etudiants e ON n.etudiant_id = e.id JOIN cours c ON n.cours_id = c.id ORDER BY n.valeur DESC;"},
            {"label": "📊 Moyenne par Module (GROUP BY)", "sql": "SELECT c.intitule, ROUND(AVG(n.valeur), 2) AS moyenne_module FROM notes n JOIN cours c ON n.cours_id = c.id GROUP BY c.intitule;"},
            {"label": "📖 Tous les Cours", "sql": "SELECT * FROM cours ORDER BY credits_ects DESC;"}
        ]
    }


def get_domain_seed_items(
    entity_slug: str,
    entity_name: str,
    fields: List[Any],
    domain: Optional[str] = None,
    brand_name: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Génère 3 enregistrements métier riches pour pré-remplir les bases et consoles CRUD."""
    slug = _normalize(entity_slug)
    norm_domain = _normalize(domain or "")
    brand_suffix = f" — {brand_name}" if brand_name else ""
    brand_paren = f" ({brand_name})" if brand_name else ""
    
    if "boulangerie" in slug or "pain" in slug or "patisserie" in slug:
        return [
            {"id": 1, "designation": "Baguette Tradition Label Rouge", "rayon": "Pain & Baguette", "prix": 1.30, "bio_label": True, "disponible": True},
            {"id": 2, "designation": "Croissant Pur Beurre d'Isigny AOP", "rayon": "Viennoiserie", "prix": 1.50, "bio_label": True, "disponible": True},
            {"id": 3, "designation": "Tartelette Framboises Fraîches & Pistache", "rayon": "Pâtisserie Fine", "prix": 4.20, "bio_label": False, "disponible": True},
        ]
    if "pharmacie" in slug or "medicament" in slug:
        return [
            {"id": 1, "nom": "Paracétamol Conseil 1000 mg", "forme_dosage": "Boîte de 8 gélules", "prix": 2.45, "sur_ordonnance": False, "quantite_stock": 140},
            {"id": 2, "nom": "Spray Nasal Eau de Mer Isotonique", "forme_dosage": "Flacon spray 100 ml", "prix": 5.90, "sur_ordonnance": False, "quantite_stock": 48},
            {"id": 3, "nom": "Complexe Vitamine C & Zinc Immunité", "forme_dosage": "Boîte de 30 comprimés", "prix": 9.80, "sur_ordonnance": False, "quantite_stock": 32},
        ]
    if "garage" in slug or "intervention" in slug or "mecanique" in slug:
        return [
            {"id": 1, "immatriculation": "Renault Clio V (1234-AB-75)", "type_travaux": "Révision Complète & Vidange Synthétique", "montant_estime": 149.00, "statut": "Prêt pour restitution", "date_depot": "2026-04-14"},
            {"id": 2, "immatriculation": "Peugeot 3008 GT (5678-CD-92)", "type_travaux": "Remplacement Disques & Plaquettes Avant", "montant_estime": 220.00, "statut": "En cours", "date_depot": "2026-04-16"},
            {"id": 3, "immatriculation": "Volkswagen Golf VII (9012-EF-69)", "type_travaux": "Diagnostic Électronique & Remplacement Batterie", "montant_estime": 115.00, "statut": "Pris en charge", "date_depot": "2026-04-18"},
        ]
    if "immobilier" in slug or "bien" in slug:
        return [
            {"id": 1, "titre": "Appartement T3 Vue Panoramique", "type_bien": "Appartement", "surface_m2": 68.5, "prix_ou_loyer": 950.0, "statut": "Disponible"},
            {"id": 2, "titre": "Villa Contemporaine avec Jardin & Piscine", "type_bien": "Villa", "surface_m2": 145.0, "prix_ou_loyer": 420000.0, "statut": "Disponible"},
            {"id": 3, "titre": "Studio Meublé Tout Confort", "type_bien": "Studio", "surface_m2": 24.0, "prix_ou_loyer": 550.0, "statut": "Loué"},
        ]
    if "avocat" in slug or "juridique" in slug:
        return [
            {"id": 1, "reference": "Affaire SAS InnovTech c/ Concurrence", "client_nom": "InnovTech SAS", "branche_droit": "Droit des Affaires & Propriété Intellectuelle", "statut": "Pré-contentieux", "date_ouverture": "2026-02-15"},
            {"id": 2, "reference": "Audit Conformité RGPD & Contrats Cadres", "client_nom": "Groupe Atlas Logistique", "branche_droit": "Droit du Numérique & Data", "statut": "En cours", "date_ouverture": "2026-03-01"},
            {"id": 3, "reference": "Négociation Accord d'Entreprise & Télétravail", "client_nom": "SARL Bâtiment & Travaux", "branche_droit": "Droit Social & Relations Salariées", "statut": "Clôturé", "date_ouverture": "2026-01-20"},
        ]
    if "fitness" in slug or "gym" in slug or "abonnement" in slug:
        return [
            {"id": 1, "titre": "Pass Illimité Cardio & Musculation", "formule": "Cardio, Musculation & Vestiaires", "prix_mensuel": 39.99, "acces_illimite": True, "statut": "Actif"},
            {"id": 2, "titre": "Pack Coaching Privé Performance", "formule": "10 Séances Personnalisées & Bilan Nutrition", "prix_mensuel": 89.00, "acces_illimite": True, "statut": "Places limitées"},
            {"id": 3, "titre": "Abonnement Cours Collectifs Yoga & Pilates", "formule": "Accès illimité à tous les cours studio", "prix_mensuel": 49.50, "acces_illimite": False, "statut": "Actif"},
        ]
    if "produit" in slug and not any(w in slug for w in ["boulangerie", "pain", "patisserie"]):
        return [
            {"id": 1, "designation": "PC Portable Pro Ultra 15", "categorie": "High-Tech", "prix_unitaire": 1299.99, "quantite_stock": 14, "seuil_alerte": 3},
            {"id": 2, "designation": "Écran 4K 27 Pouces HDR", "categorie": "Périphériques", "prix_unitaire": 349.50, "quantite_stock": 8, "seuil_alerte": 2},
            {"id": 3, "designation": "Clavier Mécanique Sans Fil", "categorie": "Accessoires", "prix_unitaire": 89.90, "quantite_stock": 25, "seuil_alerte": 5},
        ]
    if "livre" in slug:
        return [
            {"id": 1, "titre": "Le Petit Prince", "auteur": "Antoine de Saint-Exupéry", "isbn": "978-0156012195", "annee_publication": 1943, "disponible": True},
            {"id": 2, "titre": "1984", "auteur": "George Orwell", "isbn": "978-0451524935", "annee_publication": 1949, "disponible": False},
            {"id": 3, "titre": "L'Étranger", "auteur": "Albert Camus", "isbn": "978-2070360024", "annee_publication": 1942, "disponible": True},
        ]
    if "animal" in slug or "animaux" in slug:
        return [
            {"id": 1, "nom": "Max", "espece": "Chien", "race": "Golden Retriever", "age": 3, "proprietaire": "Karim Tazi"},
            {"id": 2, "nom": "Luna", "espece": "Chat", "race": "Siamois", "age": 2, "proprietaire": "Sara Bennani"},
            {"id": 3, "nom": "Rocky", "espece": "Chien", "race": "Berger Allemand", "age": 5, "proprietaire": "Omar Fassi"},
        ]
    if "etudiant" in slug:
        return [
            {"id": 1, "nom": "Amine Alami", "filiere": "Informatique & IA", "annee_promotion": 2026, "email": "a.alami@univ.ma"},
            {"id": 2, "nom": "Sara Idrissi", "filiere": "Data Science", "annee_promotion": 2026, "email": "s.idrissi@univ.ma"},
            {"id": 3, "nom": "Karim Bennani", "filiere": "Génie Logiciel", "annee_promotion": 2025, "email": "k.bennani@univ.ma"},
        ]
    if "chambre" in slug or "hotel" in slug:
        return [
            {"id": 1, "type_chambre": "Suite Deluxe Vue Mer", "capacite_personnes": 2, "prix_nuit": 180.0, "disponible": True},
            {"id": 2, "type_chambre": "Chambre Double Standard", "capacite_personnes": 2, "prix_nuit": 95.0, "disponible": True},
            {"id": 3, "type_chambre": "Chambre Simple Éco", "capacite_personnes": 1, "prix_nuit": 65.0, "disponible": False},
        ]
    if "plat" in slug or "restaurant" in slug:
        return [
            {"id": 1, "nom": "Tajine d'Agneau aux Pruneaux", "categorie": "Plat", "description": "Agneau mijoté avec amandes grillées", "prix": 16.50, "vegetarien": False},
            {"id": 2, "nom": "Couscous Royal aux Sept Légumes", "categorie": "Plat", "description": "Semoule fine vapeur avec bouillon parfumé", "prix": 18.00, "vegetarien": False},
            {"id": 3, "nom": "Pastilla au Lait et Amandes", "categorie": "Dessert", "description": "Feuilletage croustillant et fleur d'oranger", "prix": 7.50, "vegetarien": True},
        ]
    if "vehicule" in slug:
        return [
            {"id": 1, "immatriculation": "12345-A-1", "marque_modele": "Renault Clio V", "kilometrage": 42000, "statut": "disponible"},
            {"id": 2, "immatriculation": "67890-B-2", "marque_modele": "Peugeot 3008 GT", "kilometrage": 68000, "statut": "en_mission"},
            {"id": 3, "immatriculation": "11223-C-3", "marque_modele": "Toyota Hilux 4x4", "kilometrage": 95000, "statut": "maintenance"},
        ]

    if "video" in slug:
        return [
            {
                "id": 1,
                "titre": "Océan Pacifique & Récifs Sauvages",
                "url": "https://assets.mixkit.co/videos/preview/mixkit-waves-in-the-water-1164-large.mp4",
                "poster": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=1200&q=80",
                "description": "Vue cinématique aérienne des vagues turquoise et de l'horizon océanique.",
                "duree_sec": 34,
                "auteur": "OceanVisions 4K",
                "categorie": "Nature"
            },
            {
                "id": 2,
                "titre": "Nébuleuse & Poussières d'Étoiles",
                "url": "https://assets.mixkit.co/videos/preview/mixkit-stars-in-space-1610-large.mp4",
                "poster": "https://images.unsplash.com/photo-1506703719100-a0f3a48c0f86?w=1200&q=80",
                "description": "Voyage immersif au cœur des étoiles filantes et galaxies lointaines.",
                "duree_sec": 48,
                "auteur": "AstroLab Cinema",
                "categorie": "Espace"
            },
            {
                "id": 3,
                "titre": "Mégalopole Moderne en Mouvement (Time-lapse)",
                "url": "https://assets.mixkit.co/videos/preview/mixkit-traffic-in-a-busy-city-at-night-4264-large.mp4",
                "poster": "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?w=1200&q=80",
                "description": "Flux lumineux et gratte-ciels scintillants au cœur du quartier d'affaires.",
                "duree_sec": 28,
                "auteur": "UrbanLight Productions",
                "categorie": "Urbain"
            },
            {
                "id": 4,
                "titre": "Cascade Sauvage en Forêt Tropicale",
                "url": "https://assets.mixkit.co/videos/preview/mixkit-waterfall-in-forest-2213-large.mp4",
                "poster": "https://images.unsplash.com/photo-1448375240586-882707db888b?w=1200&q=80",
                "description": "Chute d'eau cristalline ruisselant au milieu d'une végétation luxuriante.",
                "duree_sec": 42,
                "auteur": "NatureLife 4K",
                "categorie": "Nature"
            }
        ]
    if "meteo" in slug or "weather" in slug:
        return [
            {"id": 1, "ville": "Paris", "temperature": 18.5, "condition": "Ensoleillé", "humidite": 52, "vent_kmh": 14.2, "date": "Aujourd'hui"},
            {"id": 2, "ville": "Casablanca", "temperature": 23.0, "condition": "Ensoleillé", "humidite": 65, "vent_kmh": 18.0, "date": "Aujourd'hui"},
            {"id": 3, "ville": "Tokyo", "temperature": 16.0, "condition": "Nuageux", "humidite": 70, "vent_kmh": 9.5, "date": "Aujourd'hui"},
            {"id": 4, "ville": "New York", "temperature": 14.2, "condition": "Pluvieux", "humidite": 82, "vent_kmh": 22.1, "date": "Aujourd'hui"},
        ]
    if "pomodoro" in slug or "session" in slug:
        return [
            {"id": 1, "nom_tache": "Implémentation Composants UI", "type_cycle": "Travail (25m)", "duree_minutes": 25, "statut": "Terminé", "date_heure": "10:00 - 10:25"},
            {"id": 2, "nom_tache": "Revue d'Architecture & Tests", "type_cycle": "Travail (25m)", "duree_minutes": 25, "statut": "En cours", "date_heure": "10:35 - 11:00"},
            {"id": 3, "nom_tache": "Pause Café & Étirements", "type_cycle": "Pause courte (5m)", "duree_minutes": 5, "statut": "Terminé", "date_heure": "10:25 - 10:30"},
        ]
    if "quiz" in slug:
        return [
            {"id": 1, "question": "Quelle méthode HTTP est traditionnellement idempotente ?", "options": "GET,POST,PATCH,PUT", "bonne_reponse": "GET", "explication": "Les requêtes GET et PUT sont idempotentes selon la norme RFC 7231.", "points": 10},
            {"id": 2, "question": "Quel composant gère la concurrence en mémoire en Python ?", "options": "GIL,GC,JIT,AST", "bonne_reponse": "GIL", "explication": "Le Global Interpreter Lock régule l'exécution concurrente des threads CPython.", "points": 10},
            {"id": 3, "question": "Quel code HTTP indique la création réussie d'une ressource ?", "options": "200,201,204,202", "bonne_reponse": "201", "explication": "HTTP 201 Created signale qu'une ressource a été instanciée avec succès.", "points": 10},
        ]
    if "photo" in slug:
        return [
            {"id": 1, "titre": "Lacs d'Émeraude & Forêt Alpine", "url": "https://images.unsplash.com/photo-1506744038136-46273834b3fb?w=1200&q=80", "description": "Panorama majestueux sur les eaux calmes d'un lac de haute montagne.", "auteur": "Alexandre Dumas", "categorie": "Nature"},
            {"id": 2, "titre": "Désert de Sable & Voûte Céleste", "url": "https://images.unsplash.com/photo-1506703719100-a0f3a48c0f86?w=1200&q=80", "description": "Dunes dorées sculptées par le vent sous une nuit étoilée limpide.", "auteur": "Fatima Zahra", "categorie": "Voyage"},
            {"id": 3, "titre": "Pont Suspendu dans la Brume", "url": "https://images.unsplash.com/photo-1503899036084-c55cdd92da26?w=1200&q=80", "description": "Ouvrage architectural perçant le brouillard matinal à l'aube.", "auteur": "Julien Moreau", "categorie": "Architecture"},
            {"id": 4, "titre": "Plage Tropicale & Eaux Turquoises", "url": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=1200&q=80", "description": "Sable fin et cocotiers au coucher de soleil sur l'océan Indien.", "auteur": "Sophie Martin", "categorie": "Évasion"},
        ]
    if "depense" in slug or "budget" in slug or "expense" in slug:
        return [
            {"id": 1, "titre": "Abonnement Fibre Pro & Serveurs", "montant": 64.90, "categorie": "Services Numériques", "type_mouvement": "debit", "date_operation": "2026-04-02"},
            {"id": 2, "titre": "Facture Énergie & Électricité", "montant": 128.50, "categorie": "Charges Locatives", "type_mouvement": "debit", "date_operation": "2026-04-08"},
            {"id": 3, "titre": "Virement Honoraire Projet Alpha", "montant": 1850.00, "categorie": "Revenus Professionnels", "type_mouvement": "credit", "date_operation": "2026-04-15"},
        ]
    if "note" in slug and not any(w in slug for w in ["scolaire", "examen", "etudiant"]):
        return [
            {"id": 1, "titre": "Feuille de Route Produit Multi-Agents", "contenu_markdown": "## Objectifs Stratégiques\n- Usine logicielle 100% autonome\n- Classification NLP souveraine\n- Zéro hallucination CRUD.", "categorie": "Ingénierie", "statut": "publie", "date_creation": "2026-04-10"},
            {"id": 2, "titre": "Guide Clean Architecture & SOLID", "contenu_markdown": "### Principes Clés\n1. Responsabilité unique par agent.\n2. Logging stable à basse cardinalité.\n3. Vanilla CSS et variables :root.", "categorie": "Architecture", "statut": "publie", "date_creation": "2026-04-12"},
            {"id": 3, "titre": "Idées & Inspirations UI/UX", "contenu_markdown": "- Transitions fluides CSS pur\n- Jauges circulaires pour le focus\n- Micro-interactions haptiques", "categorie": "Design", "statut": "brouillon", "date_creation": "2026-04-18"},
        ]
    if "habitude" in slug or "habit" in slug:
        return [
            {"id": 1, "titre": "Session de Méditation Matinale", "frequence": "Quotidien", "serie_actuelle": 18, "statut_jour": "fait", "date_creation": "2026-03-01"},
            {"id": 2, "titre": "Lecture Technique (30 mins)", "frequence": "Quotidien", "serie_actuelle": 12, "statut_jour": "fait", "date_creation": "2026-03-10"},
            {"id": 3, "titre": "Entraînement Cardio & Mobilité", "frequence": "3x / semaine", "serie_actuelle": 6, "statut_jour": "a_faire", "date_creation": "2026-03-15"},
        ]
    if "candidat" in slug or "recrutement" in slug:
        return [
            {"id": 1, "nom_candidat": "Yassine Mansouri", "poste": "Lead Architecte IA & MLOps", "email": "y.mansouri@expert.ma", "statut": "Entretien Technique", "date_postulation": "2026-04-05"},
            {"id": 2, "nom_candidat": "Sara El Idrissi", "poste": "Ingénieure Backend FastAPI", "email": "s.idrissi@tech.ma", "statut": "Offre Émise", "date_postulation": "2026-04-09"},
            {"id": 3, "nom_candidat": "Karim Bennani", "poste": "Designer UI/UX Systèmes", "email": "k.bennani@design.ma", "statut": "Reçu", "date_postulation": "2026-04-14"},
        ]
    if any(k in slug for k in ("ecole", "universite", "school", "academie", "academy", "campus", "institut", "lycee", "faculte", "formation")) or (
        "universitaire" in norm_domain and "etudiant" not in slug
    ):
        return [
            {
                "id": 1,
                "titre": f"Cycle Ingénieur & Sciences du Numérique{brand_suffix}",
                "description": f"Programme grande école en génie logiciel, intelligence artificielle et systèmes distribués{brand_paren}.",
                "categorie": "Formation Ingénieur",
                "statut": "Admissions ouvertes",
            },
            {
                "id": 2,
                "titre": f"Bachelor Développement Web, Data & Cloud{brand_suffix}",
                "description": "Cursus professionnalisant sur 3 ans avec projets encadrés, stages en entreprise et certifications.",
                "categorie": "Programme Bachelor",
                "statut": "Accrédité",
            },
            {
                "id": 3,
                "titre": f"Vie de Campus, Laboratoires & International{brand_paren}",
                "description": "Hub d'innovation étudiante, double-diplômes internationaux et accompagnement carrière dédié.",
                "categorie": "Campus & Recherche",
                "statut": "Rentrée 2026",
            },
        ]
    if any(k in slug for k in ("clinique", "dentaire", "dentiste", "dental", "medical", "cabinet", "medecin", "hopital", "sante")) or (
        "soins medicaux" in norm_domain and "animal" not in slug and "veterinaire" not in slug
    ):
        return [
            {
                "id": 1,
                "titre": f"Implantologie & Prothèses Sur-Mesure{brand_suffix}",
                "description": f"Plateau technique numérique 3D pour restaurations esthétiques et implants haute précision{brand_paren}.",
                "categorie": "Soins Spécialisés",
                "statut": "Rendez-vous sous 48h",
            },
            {
                "id": 2,
                "titre": "Orthodontie Moderne & Aligneurs",
                "description": "Suivi orthodontique adulte et enfant avec empreintes optiques indolores et planification digitale.",
                "categorie": "Orthodontie",
                "statut": "Sur rendez-vous",
            },
            {
                "id": 3,
                "titre": "Bilan Préventif, Hygiène & Urgences",
                "description": "Consultations complètes, prophylaxie avancée et prise en charge rapide des urgences cliniques.",
                "categorie": "Prévention",
                "statut": "Disponible",
            },
        ]
    if any(k in slug for k in ("cyber", "cybersecurite", "pentest", "infosec", "securite", "soc")) or (
        "cybersecurite" in norm_domain and "password" not in slug and "mot_de_passe" not in slug
    ):
        return [
            {
                "id": 1,
                "titre": f"Audit d'Intrusion & Pentest Web / API{brand_suffix}",
                "description": "Tests d'intrusion boîte noire/grise OWASP ASVS avec plan de remédiation priorisé pour vos équipes.",
                "categorie": "Audit Offensif",
                "statut": "Certifié PASSI",
            },
            {
                "id": 2,
                "titre": "Centre Opérationnel SOC 24/7 & EDR",
                "description": "Détection continue des menaces, corrélation SIEM et réponse coordonnée aux incidents critiques.",
                "categorie": "Défense Managée",
                "statut": "SLA < 15 min",
            },
            {
                "id": 3,
                "titre": "Gouvernance ISO 27001 & Conformité NIS2",
                "description": "Accompagnement complet d'analyse de risques EBIOS RM, politiques de sécurité et préparation à l'audit.",
                "categorie": "Conformité & GRC",
                "statut": "Disponible",
            },
        ]
    if any(k in slug for k in ("cafe", "coffee", "salon", "bistro", "barista")) or (
        "gastronomie" in norm_domain and brand_name and ("coffee" in _normalize(brand_name) or "cafe" in _normalize(brand_name))
    ):
        return [
            {
                "id": 1,
                "titre": f"Espresso Origine Éthiopie Yirgacheffe{brand_suffix}",
                "description": "Torréfaction artisanale légère aux notes florales de jasmin et bergamote, extrait sur machine à levier.",
                "prix": 3.80,
                "categorie": "Café de Spécialité",
                "statut": "Disponible",
            },
            {
                "id": 2,
                "titre": "Matcha Ceremonial Latte & Lait d'Avoine",
                "description": "Matcha grade cérémoniel d'Uji fouetté à la main, servi chaud ou glacé avec sirop de vanille maison.",
                "prix": 5.40,
                "categorie": "Boissons Signature",
                "statut": "Populaire",
            },
            {
                "id": 3,
                "titre": "Formule Brunch & Pâtisseries Maison",
                "description": "Assiette salée de saison, brioche feuilletée du matin, jus pressé à froid et boisson chaude au choix.",
                "prix": 16.50,
                "categorie": "Salon & Brunch",
                "statut": "Week-end",
            },
        ]
    if "musee" in slug or "museum" in slug or "bibliotheque" in norm_domain:
        return [
            {
                "id": 1,
                "titre": f"Collections Numériques & Fonds Patrimonial{brand_suffix}",
                "description": "Accès libre à plus de 35 000 ouvrages, périodiques spécialisés et archives documentaires consultables.",
                "categorie": "Collections",
                "statut": "En libre accès",
            },
            {
                "id": 2,
                "titre": "Expositions, Conférences & Ateliers",
                "description": "Programmation culturelle hebdomadaire ouverte au public, rencontres d'auteurs et ateliers numériques.",
                "categorie": "Programmation",
                "statut": "Entrée libre",
            },
            {
                "id": 3,
                "titre": "Espaces d'Étude & Prêt Multi-Supports",
                "description": "Salles calmes connectées, réservation de places et emprunt simplifié de livres et liseuses.",
                "categorie": "Services Lecteurs",
                "statut": "Ouvert 6j/7",
            },
        ]

    # Générateur contextuel réaliste si l'entité n'est pas dans la liste pré-configurée
    sample_items = []
    semantic_titles = [f"{entity_name} Alpha", f"{entity_name} Nova", f"{entity_name} Horizon"]
    semantic_statuses = ["Actif", "En cours", "Validé"]
    semantic_categories = ["Standard", "Professionnel", "Prioritaire"]

    for idx in range(1, 4):
        item: Dict[str, Any] = {"id": idx}
        for f in fields:
            fname = f[0].lower()
            ftype = f[1]
            if fname == "id":
                continue
            if ftype == "int":
                item[f[0]] = idx * 10
            elif ftype == "float":
                item[f[0]] = round(idx * 49.90, 2)
            elif ftype == "bool":
                item[f[0]] = (idx % 2 == 1)
            else:
                if any(w in fname for w in ["titre", "nom", "name", "label", "title"]):
                    item[f[0]] = semantic_titles[idx - 1]
                elif any(w in fname for w in ["statut", "status", "etat", "state"]):
                    item[f[0]] = semantic_statuses[idx - 1]
                elif any(w in fname for w in ["categorie", "category", "type", "genre"]):
                    item[f[0]] = semantic_categories[idx - 1]
                elif any(w in fname for w in ["email", "mail"]):
                    item[f[0]] = f"contact{idx}@{slug.replace('_', '-')}.com"
                elif any(w in fname for w in ["description", "details", "contexte"]):
                    item[f[0]] = f"Dossier opérationnel et suivi de gestion pour {entity_name} #{idx}"
                elif any(w in fname for w in ["date"]):
                    item[f[0]] = f"2026-04-{10 * idx:02d}"
                else:
                    item[f[0]] = f"{entity_name} Ref-{idx:03d}"
        sample_items.append(item)
    return sample_items

