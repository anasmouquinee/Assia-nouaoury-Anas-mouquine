"""Interface utilisateur Streamlit (TP5) pour piloter le système multi-agents et l'auto-apprentissage."""
import json
import os
import re
import sys
import time
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from models.orchestrator import MultiAgentOrchestrator
from models.auto_learner import AutoLearningEngine, ACTIVE_HISTORY_FILE

st.set_page_config(
    page_title="Multi-Agent Software Studio & Auto-Learning",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# En-tête
st.title("🤖 Usine Logicielle Multi-Agents & Auto-Apprentissage")
st.caption("Du cadrage au paquet : collaboration autonome d'agents spécialisés, détection d'écarts et auto-apprentissage continu")

# Navigation principale par onglets
main_tab_studio, main_tab_auto = st.tabs([
    "🚀 Usine Multi-Agents (Génération)",
    "🧠 Auto-Apprentissage & Benchmark Continu"
])

# ==============================================================================
# ONGLET 1 : USINE MULTI-AGENTS (GÉNÉRATION STANDARD)
# ==============================================================================
with main_tab_studio:
    # Barre latérale : Sélection de cas d'exemples
    with st.sidebar:
        st.header("⚙️ Configuration Usine")
        samples_path = ROOT / "data" / "sample_requests.json"
        samples = []
        if samples_path.is_file():
            samples = json.loads(samples_path.read_text(encoding="utf-8"))

        sample_options = ["(Personnalisé)"] + [f"{s['id']} : {s['title']}" for s in samples]
        selected_sample = st.selectbox("Charger un exemple prédéfini :", sample_options)

        if "current_sample" not in st.session_state:
            st.session_state["current_sample"] = selected_sample
            st.session_state["proj_title_val"] = ""
            st.session_state["user_prompt_val"] = ""

        if st.session_state["current_sample"] != selected_sample:
            st.session_state["current_sample"] = selected_sample
            if selected_sample == "(Personnalisé)":
                st.session_state["proj_title_val"] = ""
                st.session_state["user_prompt_val"] = ""
            else:
                idx = sample_options.index(selected_sample) - 1
                st.session_state["proj_title_val"] = samples[idx]["title"].lower().replace(" ", "-")
                st.session_state["user_prompt_val"] = samples[idx]["prompt"]

        max_retries = st.slider("Plafond de rétroaction (Max Retries)", min_value=1, max_value=5, value=3)

    # Formulaire principal
    col_input, col_action = st.columns([3, 1])

    with col_input:
        project_title = st.text_input(
            "Titre du projet (laisser vide pour auto-déduction)",
            value=st.session_state.get("proj_title_val", ""),
            placeholder="Laisser vide pour auto-déduction",
            key="proj_title_input"
        )
        user_prompt = st.text_area(
            "Description du besoin logiciel",
            value=st.session_state.get("user_prompt_val", ""),
            placeholder="Ex: make a website for calculating total of lines in a dataset",
            height=100,
            key="user_prompt_input"
        )

    with col_action:
        st.write(" ")
        st.write(" ")
        start_generation = st.button("🚀 Lancer l'Orchestration", type="primary", use_container_width=True)

    if start_generation:
        if not user_prompt.strip():
            st.error("Veuillez renseigner un besoin logiciel.")
        else:
            st.info("Orchestration en cours... Collaboration des agents spécialisés.")

            # Déduire le nom du projet si laissé vide ou s'il est resté sur la valeur par défaut
            target_title = project_title.strip()
            if not target_title or (target_title in ["gestion-etudiants", "gestion etudiants"] and not any(w in user_prompt.lower() for w in ["etudiant", "student", "note", "grade"])):
                target_title = ""

            orchestrator = MultiAgentOrchestrator(max_retries=max_retries)
            progress_bar = st.progress(0)

            # Exécution du cycle
            with st.spinner("Exécution des 6 étapes (Cadrage -> Modèle -> API -> Tests -> Interface -> Paquet)..."):
                final_state = orchestrator.run(user_prompt=user_prompt, project_name=target_title)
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
                    
                    # Assemblage inline pour aperçu Streamlit sécurisé (lambda pour éviter les erreurs d'échappement re.sub sur \s, \d dans JS)
                    inline_preview = re.sub(
                        r'<link[^>]*rel=["\']stylesheet["\'][^>]*href=["\']\./?styles\.css["\'][^>]*>',
                        lambda _: f"<style>\n{css_raw}\n</style>",
                        html_raw
                    )
                    inline_preview = re.sub(
                        r'<script[^>]*src=["\']\./?app\.js["\'][^>]*></script>',
                        lambda _: f"<script>\n{js_raw}\n</script>",
                        inline_preview
                    )
                    if "<style>" not in inline_preview and css_raw:
                        inline_preview = inline_preview.replace("</head>", f"<style>{css_raw}</style></head>")
                    if "<script>" not in inline_preview and js_raw:
                        inline_preview = inline_preview.replace("</body>", f"<script>{js_raw}</script></body>")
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

# ==============================================================================
# ONGLET 2 : AUTO-APPRENTISSAGE ET BENCHMARK CONTINU (ACTIVE LEARNING)
# ==============================================================================
with main_tab_auto:
    st.header("🧠 Boucle d'Auto-Apprentissage et Évaluation Continue")
    st.markdown("""
    Ce laboratoire teste en continu l'exactitude de l'usine logicielle sur des requêtes variées et adversariales :
    1. **Génération de prompt** : via un générateur synthétique stochastique ou l'API Google Gemini.
    2. **Inférence & Production logicielle** : l'usine multi-agents analyse, conçoit, code et teste.
    3. **Évaluation d'alignement** : comparaison de l'archétype prédit vs attendu, vérification des tests pytest et OWASP.
    4. **Apprentissage actif** : en cas d'écart ou de confiance faible, le modèle est immédiatement ré-entraîné !
    """)

    col_auto_left, col_auto_right = st.columns([2, 1])

    with col_auto_left:
        gen_mode = st.radio(
            "Source de génération des prompts de test :",
            [
                "🎲 Générateur Adversarial Local (Hors-ligne / Évaluation interne)",
                "✨ Générateur Google Gemini API (Prompts dynamiques LLM)"
            ],
            index=0
        )
        gemini_api_key_input = ""
        if "Gemini" in gen_mode:
            env_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or ""
            if env_key:
                st.caption(f"🔑 Clé Gemini active détectée dans l'environnement (`{env_key[:6]}...{env_key[-4:]}`)")
            gemini_api_key_input = st.text_input(
                "Remplacer par une autre clé API Gemini (optionnel) :",
                type="password",
                placeholder="Laisser vide pour utiliser la clé de l'environnement"
            )

    with col_auto_right:
        n_iterations = st.slider("Nombre de cycles d'auto-apprentissage :", min_value=1, max_value=20, value=5)
        st.write(" ")
        btn_start_auto = st.button("⚡ Lancer l'Auto-Apprentissage", type="primary", use_container_width=True)

    engine = AutoLearningEngine()

    if btn_start_auto:
        mode_val = "gemini" if "Gemini" in gen_mode else "synthetic"
        progress_auto = st.progress(0)
        status_auto = st.empty()

        for step in range(1, n_iterations + 1):
            status_auto.info(f"⏳ Cycle {step}/{n_iterations} en cours : Génération, Inférence, Évaluation...")
            eval_res, summary = engine.run_cycle(mode=mode_val, gemini_api_key=gemini_api_key_input or None)
            progress_auto.progress(int((step / n_iterations) * 100))
            time.sleep(0.05)

        status_auto.success(f"✅ Session d'auto-apprentissage terminée avec succès ({n_iterations} cycles exécutés) !")

    # Résumé des métriques consolidées
    st.divider()
    summary = engine.get_summary_metrics()
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Précision Globale", f"{summary['accuracy_rate']}%", f"{summary['total_tries']} essais cumulés")
    k2.metric("Taux de Passage Pytest", f"{summary['pytest_pass_rate']}%")
    k3.metric("Conformité OWASP Moyenne", f"{summary['avg_owasp_score']}/100")
    k4.metric("Ré-entraînements IA Déclenchés", summary['retraining_count'], f"{summary['active_samples_count']} échantillons actifs")

    # Visualisation de la courbe d'apprentissage
    if engine.history:
        st.divider()
        col_c1, col_c2 = st.columns([2, 1])

        with col_c1:
            st.subheader("📈 Courbe d'Apprentissage & Score d'Alignement")
            df_hist = pd.DataFrame(engine.history)
            if "iteration" in df_hist.columns and "alignment_score" in df_hist.columns:
                df_chart = df_hist[["iteration", "alignment_score"]].copy()
                df_chart["Score d'Alignement (%)"] = df_chart["alignment_score"] * 100.0
                st.line_chart(df_chart.set_index("iteration")["Score d'Alignement (%)"])

        with col_c2:
            st.subheader("📊 Distribution des Essais")
            if "expected_archetype" in df_hist.columns:
                arch_dist = df_hist["expected_archetype"].value_counts()
                st.bar_chart(arch_dist)

        st.subheader("📋 Historique Détaillé des Essais et Diagnostics")
        display_cols = [
            "iteration", "timestamp", "prompt", "expected_archetype", "predicted_archetype",
            "confidence", "pytest_status", "owasp_score", "alignment_score", "status", "retrained"
        ]
        available_cols = [c for c in display_cols if c in df_hist.columns]
        st.dataframe(df_hist[available_cols], use_container_width=True)

        col_b1, col_b2 = st.columns([3, 1])
        with col_b2:
            if st.button("🧹 Réinitialiser l'Historique de Benchmark", use_container_width=True):
                if ACTIVE_HISTORY_FILE.exists():
                    ACTIVE_HISTORY_FILE.unlink()
                st.rerun()
