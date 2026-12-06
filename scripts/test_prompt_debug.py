from models.nlp_engine import normalize_text, is_sql_request, is_dataset_analysis_request, detect_project_type
import joblib

p = "Peux-tu m'aider à concevoir une base de données SQLite normalisée pour gérer les stocks et les commandes d'une petite boutique, avec des requêtes complexes pour analyser les meilleures ventes ?"
print("Prompt:", p)
print("Normalized:", normalize_text(p))
print("is_sql_request:", is_sql_request(p))
print("is_dataset_analysis_request:", is_dataset_analysis_request(p))
print("detect_project_type:", detect_project_type(p))

model = joblib.load("models/software_model.joblib")
print("ML predict:", model.predict(p))
