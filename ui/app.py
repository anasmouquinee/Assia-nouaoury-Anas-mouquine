"""Interface utilisateur Streamlit (TP5) pour piloter le système multi-agents."""
import streamlit as st
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from models.orchestrator import MultiAgentOrchestrator

st.set_page_config(
    page_title="Multi-Agent Software Studio",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# En-tête
st.title("🤖 Usine Logicielle Multi-Agents")
st.caption("Du cadrage au paquet : collaboration autonome d'agents spécialisés avec rétroaction")

# Barre latérale : Sélection de cas d'exemples
with st.sidebar:
    st.header("⚙️ Configuration")
    samples_path = ROOT / "data" / "sample_requests.json"
    samples = []
    if samples_path.is_file():
        samples = json.loads(samples_path.read_text(encoding="utf-8"))

    sample_options = ["(Personnalisé)"] + [f"{s['id']} : {s['title']}" for s in samples]
    selected_sample = st.selectbox("Charger un exemple prédéfini :", sample_options)

    default_prompt = "Créer une API de gestion des étudiants avec notes, filières et calcul de moyennes."
    default_title = "gestion-etudiants"

    if selected_sample != "(Personnalisé)":
        idx = sample_options.index(selected_sample) - 1
        default_prompt = samples[idx]["prompt"]
        default_title = samples[idx]["title"].lower().replace(" ", "-")

    max_retries = st.slider("Plafond de rétroaction (Max Retries)", min_value=1, max_value=5, value=3)

# Formulaire principal
col_input, col_action = st.columns([3, 1])

with col_input:
    project_title = st.text_input("Titre du projet", value=default_title)
    user_prompt = st.text_area("Description du besoin logiciel", value=default_prompt, height=100)

with col_action:
    st.write(" ")
    st.write(" ")
    start_generation = st.button("🚀 Lancer l'Orchestration", type="primary", use_container_width=True)

if start_generation:
    if not user_prompt.strip():
        st.error("Veuillez renseigner un besoin logiciel.")
    else:
        st.info("Orchestration en cours... Collaboration des agents spécialisés.")

        orchestrator = MultiAgentOrchestrator(max_retries=max_retries)
        progress_bar = st.progress(0)

        # Exécution du cycle
        with st.spinner("Exécution des 6 étapes (Cadrage -> Modèle -> API -> Tests -> Interface -> Paquet)..."):
            final_state = orchestrator.run(user_prompt=user_prompt, project_name=project_title)
            out_dir = orchestrator.save_artifacts_to_disk(final_state, ROOT)

        progress_bar.progress(100)

        # Métriques
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Statut", final_state.get("stage", "").upper(), "Complet")
        m2.metric("Boucles Arrière (Rétroaction)", final_state.get("retry_count", 0))
        m3.metric("Tests Pytest", final_state.get("test_results", {}).get("status", "PASS"))
        m4.metric("Audit Sécurité", f"{final_state.get('security_audit', {}).get('owasp_score', 100)}/100")

        st.success(f"Projet généré et sauvegardé avec succès dans : `{out_dir}`")

        # Visualisation des artefacts par étape
        st.divider()
        st.subheader("📦 Artefacts générés par le système")

        tab_cad, tab_mod, tab_api, tab_tests, tab_ui, tab_pkg, tab_log = st.tabs([
            "1. Cadrage",
            "2. Modèle",
            "3. API",
            "4. Tests & Sécurité",
            "5. Interface",
            "6. Paquet (DevOps)",
            "📋 Journal d'Audit"
        ])

        with tab_cad:
            st.markdown(final_state.get("cadrage", {}).get("markdown_spec", "Aucun cadrage"))

        with tab_mod:
            st.json(final_state.get("modele", {}))

        with tab_api:
            for fname, code in final_state.get("api_code", {}).items():
                st.write(f"**Fichier : `{fname}`**")
                st.code(code, language="python")

        with tab_tests:
            col_t1, col_t2 = st.columns(2)
            with col_t1:
                st.subheader("Suite de tests pytest")
                for fname, code in final_state.get("test_code", {}).items():
                    st.code(code, language="python")
            with col_t2:
                st.subheader("Rapport de Sécurité OWASP")
                st.json(final_state.get("security_audit", {}))

        with tab_ui:
            # Rendu visuel direct si le site web HTML est présent
            if "public/index.html" in final_state.get("interface_code", {}):
                st.subheader("🌐 Aperçu Visuel Direct du Site Web")
                html_raw = final_state["interface_code"]["public/index.html"]
                css_raw = final_state["interface_code"].get("public/styles.css", "")
                js_raw = final_state["interface_code"].get("public/app.js", "")
                
                # Assemblage inline pour aperçu Streamlit sécurisé
                inline_preview = html_raw.replace('<link rel="stylesheet" href="styles.css">', f"<style>{css_raw}</style>")
                inline_preview = inline_preview.replace('<script src="app.js"></script>', f"<script>{js_raw}</script>")
                st.components.v1.html(inline_preview, height=650, scrolling=True)
                st.divider()

            st.subheader("Code Source de l'Interface")
            for fname, code in final_state.get("interface_code", {}).items():
                st.write(f"**Fichier : `{fname}`**")
                lang = "html" if fname.endswith(".html") else "css" if fname.endswith(".css") else "javascript" if fname.endswith(".js") else "python"
                st.code(code, language=lang)

        with tab_pkg:
            for fname, code in final_state.get("devops_config", {}).items():
                st.write(f"**`{fname}`**")
                st.code(code, language="dockerfile" if "Docker" in fname else "yaml")

        with tab_log:
            st.dataframe(final_state.get("history", []), use_container_width=True)

