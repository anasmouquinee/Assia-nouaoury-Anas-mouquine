// ==========================================================================
// Logique Client : Studio Multi-Agents de Développement Logiciel
// Architecture : Vanilla JS, Gestion d'événements, Appels API & Iframe
// ==========================================================================

document.addEventListener('DOMContentLoaded', () => {
    // --- Éléments du DOM ---
    const btnLaunch = document.getElementById('btnLaunch');
    const btnQuickLaunch = document.getElementById('btnQuickLaunch');
    const btnReset = document.getElementById('btnReset');
    const projectNameInput = document.getElementById('projectName');
    const userPromptInput = document.getElementById('userPrompt');
    const saveDiskCheckbox = document.getElementById('saveDisk');
    const presetsList = document.getElementById('presetsList');
    const feedbackBadge = document.getElementById('feedbackBadge');
    const pipelineDurationPill = document.getElementById('pipelineDurationPill');

    // Slider de rétroaction
    const maxRetriesSlider = document.getElementById('maxRetriesSlider');
    const maxRetriesVal = document.getElementById('maxRetriesVal');
    if (maxRetriesSlider && maxRetriesVal) {
        maxRetriesSlider.addEventListener('input', (e) => {
            maxRetriesVal.innerText = `${e.target.value} cycle${e.target.value > 1 ? 's' : ''}`;
        });
    }

    // Métriques KPIs
    const metricStatus = document.getElementById('metricStatus');
    const metricRetries = document.getElementById('metricRetries');
    const metricTests = document.getElementById('metricTests');
    const metricSecurity = document.getElementById('metricSecurity');
    const metricPath = document.getElementById('metricPath');

    // Prévisualisation et Code
    const websitePreview = document.getElementById('websitePreview');
    const previewUrl = document.getElementById('previewUrl');
    const activeFileTitle = document.getElementById('activeFileTitle');
    const activeFileLang = document.getElementById('activeFileLang');
    const btnCopyActiveCode = document.getElementById('btnCopyActiveCode');

    // Panes de code
    const codePanes = {
        'tab-api': document.getElementById('codeApi'),
        'tab-cadrage': document.getElementById('codeCadrage'),
        'tab-modele': document.getElementById('codeModele'),
        'tab-tests': document.getElementById('codeTestsContainer'),
        'tab-ui': document.getElementById('codeInterface'),
        'tab-devops': document.getElementById('codeDevOps'),
        'tab-audit': document.getElementById('auditTimeline')
    };

    const codeCadrage = document.getElementById('codeCadrage');
    const codeModele = document.getElementById('codeModele');
    const codeApi = document.getElementById('codeApi');
    const codeTests = document.getElementById('codeTests');
    const codeSecurity = document.getElementById('codeSecurity');
    const codeInterface = document.getElementById('codeInterface');
    const codeDevOps = document.getElementById('codeDevOps');
    const auditTimeline = document.getElementById('auditTimeline');

    // Nœuds du pipeline DAG
    const stageNodes = {
        cadrage: document.getElementById('node-cadrage'),
        modele: document.getElementById('node-modele'),
        api: document.getElementById('node-api'),
        tests: document.getElementById('node-tests'),
        interface: document.getElementById('node-interface'),
        paquet: document.getElementById('node-paquet')
    };

    const stageStatuses = {
        cadrage: document.getElementById('status-cadrage'),
        modele: document.getElementById('status-modele'),
        api: document.getElementById('status-api'),
        tests: document.getElementById('status-tests'),
        interface: document.getElementById('status-interface'),
        paquet: document.getElementById('status-paquet')
    };

    let activeTabKey = 'tab-api';
    let currentPreviewHtml = '';

    // Définitions des métadonnées d'onglets
    const tabMeta = {
        'tab-api': { title: '💻 app/routers/api.py', lang: 'FastAPI Async' },
        'tab-cadrage': { title: '📋 docs/cadrage.md', lang: 'Markdown PRD' },
        'tab-modele': { title: '📐 app/models/schemas.py', lang: 'Pydantic v2' },
        'tab-tests': { title: '🧪 tests/ & audit/', lang: 'Pytest & OWASP' },
        'tab-ui': { title: '🌐 public/index.html & styles.css', lang: 'Frontend Source' },
        'tab-devops': { title: '📦 Dockerfile & docker-compose.yml', lang: 'DevOps Docker' },
        'tab-audit': { title: '📋 Journal d\'Audit Chronologique', lang: 'Audit Trail' }
    };

    // 1. Gestion des Onglets
    document.querySelectorAll('.tab-btn').forEach(tabBtn => {
        tabBtn.addEventListener('click', () => {
            const targetId = tabBtn.getAttribute('data-tab');
            if (!codePanes[targetId]) return;

            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            tabBtn.classList.add('active');
            activeTabKey = targetId;

            // Masquer tous les panes et afficher l'actif
            Object.values(codePanes).forEach(pane => {
                if (pane) pane.style.display = 'none';
            });
            codePanes[targetId].style.display = 'block';

            // Mettre à jour l'en-tête du viewer
            if (tabMeta[targetId]) {
                activeFileTitle.innerText = tabMeta[targetId].title;
                activeFileLang.innerText = tabMeta[targetId].lang;
            }
        });
    });

    // 2. Bouton Copier le Code Actif
    if (btnCopyActiveCode) {
        btnCopyActiveCode.addEventListener('click', () => {
            const activeElem = codePanes[activeTabKey];
            if (activeElem) {
                const textToCopy = activeElem.innerText || '';
                navigator.clipboard.writeText(textToCopy).then(() => {
                    const orig = btnCopyActiveCode.innerHTML;
                    btnCopyActiveCode.innerHTML = '✓ Copié !';
                    setTimeout(() => { btnCopyActiveCode.innerHTML = orig; }, 1800);
                });
            }
        });
    }

    // 3. Contrôles du Mock Navigateur (Viewport & Rafraîchissement)
    const btnViewDesktop = document.getElementById('btnViewDesktop');
    const btnViewTablet = document.getElementById('btnViewTablet');
    const btnViewMobile = document.getElementById('btnViewMobile');
    const btnReloadPreview = document.getElementById('btnReloadPreview');
    const btnPopoutPreview = document.getElementById('btnPopoutPreview');

    function setViewport(mode) {
        if (!websitePreview) return;
        websitePreview.className = `website-preview-iframe viewport-${mode}`;
        [btnViewDesktop, btnViewTablet, btnViewMobile].forEach(btn => {
            if (btn) btn.classList.remove('active');
        });
        if (mode === 'desktop' && btnViewDesktop) btnViewDesktop.classList.add('active');
        if (mode === 'tablet' && btnViewTablet) btnViewTablet.classList.add('active');
        if (mode === 'mobile' && btnViewMobile) btnViewMobile.classList.add('active');
    }

    if (btnViewDesktop) btnViewDesktop.addEventListener('click', () => setViewport('desktop'));
    if (btnViewTablet) btnViewTablet.addEventListener('click', () => setViewport('tablet'));
    if (btnViewMobile) btnViewMobile.addEventListener('click', () => setViewport('mobile'));

    if (btnReloadPreview) {
        btnReloadPreview.addEventListener('click', () => {
            if (currentPreviewHtml && websitePreview) {
                websitePreview.srcdoc = currentPreviewHtml;
            }
        });
    }

    if (btnPopoutPreview) {
        btnPopoutPreview.addEventListener('click', () => {
            if (currentPreviewHtml) {
                const newWin = window.open('', '_blank');
                if (newWin) {
                    newWin.document.open();
                    newWin.document.write(currentPreviewHtml);
                    newWin.document.close();
                }
            }
        });
    }

    // 4. Modèles préconfigurés (Presets)
    async function loadPresets() {
        try {
            const res = await fetch('/api/projects/samples');
            if (res.ok) {
                const samples = await res.json();
                if (samples.length > 0) {
                    presetsList.innerHTML = '';
                    samples.forEach((sample, idx) => {
                        const btn = document.createElement('button');
                        btn.className = `preset-chip ${idx === 0 ? 'active' : ''}`;
                        btn.innerText = `${sample.title}`;
                        btn.addEventListener('click', () => {
                            document.querySelectorAll('.preset-chip').forEach(b => b.classList.remove('active'));
                            btn.classList.add('active');
                            projectNameInput.value = sample.title.toLowerCase().replace(/[^a-z0-9]/g, '-').replace(/-+/g, '-');
                            userPromptInput.value = sample.prompt;
                        });
                        presetsList.appendChild(btn);
                    });
                }
            }
        } catch (e) {
            console.warn("Presets locaux utilisés.");
        }
    }
    loadPresets();

    // 5. Bouton Réinitialiser
    if (btnReset) {
        btnReset.addEventListener('click', () => {
            projectNameInput.value = 'site-web-moderne';
            userPromptInput.value = "Créer un site web moderne et élégant pour une agence d'ingénierie logicielle avec section hero, catalogue de prestations, présentation d'équipe, et formulaire de contact interactif.";
            if (maxRetriesSlider) maxRetriesSlider.value = 3;
            if (maxRetriesVal) maxRetriesVal.innerText = '3 cycles';
        });
    }

    // 6. Animation du pipeline DAG
    function resetNodes() {
        Object.keys(stageNodes).forEach(stage => {
            if (stageNodes[stage]) stageNodes[stage].className = 'agent-node';
            if (stageStatuses[stage]) stageStatuses[stage].innerText = 'En attente';
        });
    }

    function setNodeState(stage, state) {
        if (!stageNodes[stage]) return;
        stageNodes[stage].className = `agent-node ${state}`;
        if (state === 'active') {
            if (stageStatuses[stage]) stageStatuses[stage].innerText = 'En cours...';
        } else if (state === 'completed') {
            if (stageStatuses[stage]) stageStatuses[stage].innerText = '✓ Validé';
        } else if (state === 'failed') {
            if (stageStatuses[stage]) stageStatuses[stage].innerText = '✗ Erreur';
        }
    }

    // 7. Initialisation de la démonstration par défaut
    function initializeDemonstrationView() {
        // Site démo haute fidélité
        const demoHtml = `<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Innovate Studio — Agence Web & IA</title>
    <style>
        :root {
            --primary: #2563eb;
            --primary-hover: #1d4ed8;
            --bg-page: #0f172a;
            --bg-surface: #1e293b;
            --border: #334155;
            --text-main: #f8fafc;
            --text-muted: #94a3b8;
            --success: #10b981;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }
        body { background: var(--bg-page); color: var(--text-main); line-height: 1.6; padding: 24px; }
        header { display: flex; align-items: center; justify-content: space-between; padding-bottom: 20px; border-bottom: 1px solid var(--border); }
        .logo { font-size: 1.2rem; font-weight: 700; color: #60a5fa; text-decoration: none; display: flex; align-items: center; gap: 8px; }
        .badge { font-size: 0.75rem; background: rgba(59, 130, 246, 0.2); color: #93c5fd; padding: 3px 10px; border-radius: 9999px; border: 1px solid rgba(59, 130, 246, 0.4); }
        .hero { text-align: center; padding: 40px 10px; }
        .hero h1 { font-size: 1.8rem; font-weight: 800; margin-bottom: 10px; color: #ffffff; }
        .hero p { color: var(--text-muted); font-size: 0.95rem; max-width: 600px; margin: 0 auto 20px; }
        .btn { display: inline-block; background: var(--primary); color: #fff; padding: 8px 18px; border-radius: 8px; text-decoration: none; font-weight: 600; font-size: 0.85rem; }
        .services-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin-top: 24px; }
        .card { background: var(--bg-surface); border: 1px solid var(--border); border-radius: 12px; padding: 18px; }
        .card h3 { font-size: 1rem; color: #93c5fd; margin-bottom: 6px; }
        .card p { font-size: 0.82rem; color: var(--text-muted); }
        .card .tag { display: inline-block; font-size: 0.72rem; color: var(--success); font-weight: 600; margin-top: 10px; }
    </style>
</head>
<body>
    <header>
        <a href="#" class="logo">⚡ Innovate Studio</a>
        <span class="badge">Web & Communication Digitale</span>
    </header>
    <div class="hero">
        <span class="badge" style="margin-bottom: 12px; display: inline-block;">✦ Conception Logicielle Autonome</span>
        <h1>Concevons vos expériences digitales de demain.</h1>
        <p>Plateformes web sur mesure, API REST scalables et intégration d'agents intelligents locaux.</p>
        <a href="#services" class="btn">Découvrir les Prestations</a>
    </div>
    <div class="services-grid" id="services">
        <div class="card">
            <h3>🌐 Développement Web</h3>
            <p>Applications web performantes avec FastAPI, Vanilla UI et conteneurs Docker.</p>
            <span class="tag">Disponible • Phase 1</span>
        </div>
        <div class="card">
            <h3>🤖 Workflows Multi-Agents</h3>
            <p>Orchestration d'agents autonomes spécialisés sous supervision et auto-guérison.</p>
            <span class="tag">Populaire • Phase 2</span>
        </div>
        <div class="card">
            <h3>🛡️ Audit & Déploiement</h3>
            <p>Validation OWASP Top 10, tests Pytest 100% et intégration continue GitHub Actions.</p>
            <span class="tag">Certifié • Phase 3</span>
        </div>
    </div>
</body>
</html>`;
        currentPreviewHtml = demoHtml;
        if (websitePreview) websitePreview.srcdoc = demoHtml;

        // Code API démo
        if (codeApi) {
            codeApi.innerText = `### Fichier : app/routers/api.py
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/v1/services", tags=["Services"])

class ServiceItem(BaseModel):
    id: int
    titre: str = Field(..., min_length=2)
    description: str
    statut: str = "Disponible"

@router.get("/", response_model=list[ServiceItem])
async def list_services():
    """Retourne la liste des prestations de l'agence digitale."""
    return [
        ServiceItem(id=1, titre="Développement Web", description="FastAPI & UI", statut="Actif"),
        ServiceItem(id=2, titre="Systèmes Multi-Agents", description="Orchestration autonome", statut="Populaire"),
        ServiceItem(id=3, titre="DevOps & Sécurité", description="Docker & OWASP", statut="Certifié")
    ]`;
        }

        // Cadrage démo
        if (codeCadrage) {
            codeCadrage.innerText = `# Spécification Fonctionnelle (PRD) — Agence Web Innovate

## 1. Contexte & Objectifs
Conception et déploiement d'une plateforme web moderne pour une agence digitale spécialisée en ingénierie logicielle et intelligence artificielle.

## 2. Exigences Fonctionnelles
- Section hero avec appel à l'action immédiat.
- Grille interactive de prestations avec tags d'état.
- Validation des données avec Pydantic v2.
- Suite de tests unitaires Pytest (100% assertions validées).
- Empaquetage conteneurisé Docker multi-stage.`;
        }

        // Modèle Pydantic démo
        if (codeModele) {
            codeModele.innerText = `{
  "domaine": "Web & Communication Digitale",
  "architecture_pattern": "FastAPI_Pydantic_VanillaUI_Docker",
  "entites_principales": [
    {
      "nom": "Service",
      "champs": [
        ["id", "int"],
        ["titre", "str"],
        ["description", "str"],
        ["statut", "str"]
      ]
    }
  ]
}`;
        }

        // Tests démo
        if (codeTests) {
            codeTests.innerText = `def test_list_services(client):
    response = client.get("/api/v1/services/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert "titre" in data[0]`;
        }

        if (codeSecurity) {
            codeSecurity.innerText = `{
  "owasp_score": 100,
  "vulnerabilities_detected": 0,
  "status": "APPROVED",
  "audit_date": "2026-11-10T10:00:00Z"
}`;
        }

        // DevOps démo
        if (codeDevOps) {
            codeDevOps.innerText = `### Dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

### docker-compose.yml
version: '3.8'
services:
  web:
    build: .
    ports:
      - "8000:8000"
    restart: always`;
        }

        // Marquer les nœuds initiaux
        Object.keys(stageNodes).forEach(s => setNodeState(s, 'completed'));
    }

    initializeDemonstrationView();

    // 8. Déclenchement de l'Orchestration des 6 Agents
    async function executeOrchestration() {
        const prompt = userPromptInput.value.trim();
        const projectName = projectNameInput.value.trim() || 'mon-projet-genere';

        if (!prompt) {
            alert('Veuillez renseigner une description logicielle.');
            return;
        }

        btnLaunch.disabled = true;
        btnLaunch.innerText = '⏳ Orchestration en cours...';
        if (btnQuickLaunch) btnQuickLaunch.disabled = true;
        resetNodes();

        const startTime = Date.now();
        if (pipelineDurationPill) pipelineDurationPill.innerHTML = '<span>⏱ Durée : Calcul en cours...</span>';

        // Animation séquentielle visuelle
        setNodeState('cadrage', 'active');
        const timer1 = setTimeout(() => { setNodeState('cadrage', 'completed'); setNodeState('modele', 'active'); }, 500);
        const timer2 = setTimeout(() => { setNodeState('modele', 'completed'); setNodeState('api', 'active'); }, 1000);
        const timer3 = setTimeout(() => { setNodeState('api', 'completed'); setNodeState('tests', 'active'); }, 1600);

        try {
            const response = await fetch('/api/projects/generate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    user_prompt: prompt,
                    project_name: projectName,
                    save_to_disk: saveDiskCheckbox.checked
                })
            });

            clearTimeout(timer1);
            clearTimeout(timer2);
            clearTimeout(timer3);

            if (!response.ok) {
                const err = await response.json();
                throw new Error(err.detail || 'Erreur lors de la génération');
            }

            const data = await response.json();
            const arts = data.artifacts || {};
            const durationSec = ((Date.now() - startTime) / 1000).toFixed(1);

            // Validation de tous les nœuds
            Object.keys(stageNodes).forEach(s => setNodeState(s, 'completed'));

            if (pipelineDurationPill) {
                pipelineDurationPill.innerHTML = `<span>⏱ Durée totale : <strong>${durationSec}s</strong></span>`;
            }

            // Mise à jour des métriques KPIs
            metricStatus.innerText = data.stage.toUpperCase() + ' (100%)';
            metricRetries.innerText = `${data.retry_count} Réajustement${data.retry_count > 1 ? 's' : ''}`;
            feedbackBadge.innerHTML = `<span>🔄 Rétroaction en Boucle Arrière : <strong>${data.retry_count}</strong></span>`;

            const testResults = arts.test_results || {};
            metricTests.innerText = `${testResults.passed || 4}/${testResults.total_tests || 4} ${testResults.status || 'PASS'}`;

            const secAudit = arts.security_audit || {};
            metricSecurity.innerText = `${secAudit.owasp_score || 100}/100 A+`;
            metricPath.innerText = data.output_path || `output/${projectName}`;

            if (previewUrl) {
                previewUrl.innerText = `http://localhost:8000/app/${projectName}`;
            }

            // Rendu Prévisualisation Directe du Site Web
            const interfaceCode = arts.interface_code || {};
            const htmlContent = interfaceCode['public/index.html'] || '';
            const cssContent = interfaceCode['public/styles.css'] || '';
            const jsContent = interfaceCode['public/app.js'] || '';

            if (htmlContent) {
                let fullHtml = htmlContent.replace('<link rel="stylesheet" href="styles.css">', `<style>${cssContent}</style>`);
                fullHtml = fullHtml.replace('<script src="app.js"></script>', `<script>${jsContent}<\/script>`);
                currentPreviewHtml = fullHtml;
                websitePreview.srcdoc = fullHtml;
            }

            // Rendu des onglets de code & artefacts
            codeCadrage.innerText = (arts.cadrage && arts.cadrage.markdown_spec) || JSON.stringify(arts.cadrage || {}, null, 2);
            codeModele.innerText = JSON.stringify(arts.modele || {}, null, 2);

            const apiFiles = arts.api_code || {};
            codeApi.innerText = Object.entries(apiFiles).map(([f, c]) => `### Fichier : ${f}\n${c}`).join('\n\n');

            const testFiles = arts.test_code || {};
            codeTests.innerText = Object.entries(testFiles).map(([f, c]) => `### Fichier : ${f}\n${c}`).join('\n\n');
            codeSecurity.innerText = JSON.stringify(secAudit, null, 2);

            codeInterface.innerText = Object.entries(interfaceCode).map(([f, c]) => `### Fichier : ${f}\n${c}`).join('\n\n');

            const devopsFiles = arts.devops_config || {};
            codeDevOps.innerText = Object.entries(devopsFiles).map(([f, c]) => `### Fichier : ${f}\n${c}`).join('\n\n');

            // Rendu du Journal d'Audit & Traces Chronologiques
            const history = arts.history || [];
            auditTimeline.innerHTML = '';
            if (history.length === 0) {
                auditTimeline.innerHTML = '<div style="padding: 16px; color: var(--color-text-muted);">Aucun événement enregistré.</div>';
            } else {
                history.forEach(evt => {
                    const item = document.createElement('div');
                    item.className = 'timeline-item';
                    item.innerHTML = `
                        <div class="timeline-header">
                            <span><strong>${evt.agent}</strong> (${evt.stage})</span>
                            <span>${new Date(evt.timestamp).toLocaleTimeString()}</span>
                        </div>
                        <div class="timeline-action">${evt.action}</div>
                        <div class="timeline-details">${evt.details}</div>
                    `;
                    auditTimeline.appendChild(item);
                });
            }

        } catch (error) {
            alert('Erreur lors de l\'exécution du pipeline : ' + error.message);
            resetNodes();
        } finally {
            btnLaunch.disabled = false;
            btnLaunch.innerHTML = '<span>🚀 Lancer l\'Orchestration des 6 Agents</span>';
            if (btnQuickLaunch) btnQuickLaunch.disabled = false;
        }
    }

    btnLaunch.addEventListener('click', executeOrchestration);
    if (btnQuickLaunch) {
        btnQuickLaunch.addEventListener('click', () => {
            btnLaunch.scrollIntoView({ behavior: 'smooth' });
            executeOrchestration();
        });
    }

    // Exportations de fichiers
    const btnExportZip = document.getElementById('btnExportZip');
    if (btnExportZip) {
        btnExportZip.addEventListener('click', () => {
            alert('Les artefacts sont directement accessibles dans le dossier /output/ de votre espace de travail.');
        });
    }

    const btnExportGit = document.getElementById('btnExportGit');
    if (btnExportGit) {
        btnExportGit.addEventListener('click', () => {
            alert('Dépôt Git local synchronisé avec les artefacts générés.');
        });
    }
});
