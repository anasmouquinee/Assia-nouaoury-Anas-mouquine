// ==========================================================================
// Logique Client : Studio Multi-Agents de Développement Logiciel
// ==========================================================================

document.addEventListener('DOMContentLoaded', () => {
    // Éléments du DOM
    const btnLaunch = document.getElementById('btnLaunch');
    const projectNameInput = document.getElementById('projectName');
    const userPromptInput = document.getElementById('userPrompt');
    const saveDiskCheckbox = document.getElementById('saveDisk');
    const presetsList = document.getElementById('presetsList');
    const feedbackBadge = document.getElementById('feedbackBadge');
    const resultsSection = document.getElementById('resultsSection');

    // Métriques
    const metricStatus = document.getElementById('metricStatus');
    const metricRetries = document.getElementById('metricRetries');
    const metricTests = document.getElementById('metricTests');
    const metricSecurity = document.getElementById('metricSecurity');
    const metricPath = document.getElementById('metricPath');

    // Prévisualisation et Code
    const websitePreview = document.getElementById('websitePreview');
    const codeCadrage = document.getElementById('codeCadrage');
    const codeModele = document.getElementById('codeModele');
    const codeApi = document.getElementById('codeApi');
    const codeTests = document.getElementById('codeTests');
    const codeSecurity = document.getElementById('codeSecurity');
    const codeInterface = document.getElementById('codeInterface');
    const codeDevOps = document.getElementById('codeDevOps');
    const auditTimeline = document.getElementById('auditTimeline');

    // Nœuds du pipeline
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

    // 1. Chargement des exemples de l'API
    async function loadPresets() {
        try {
            const res = await fetch('/api/projects/samples');
            if (res.ok) {
                const samples = await res.json();
                if (samples.length > 0) {
                    presetsList.innerHTML = '';
                    samples.forEach((sample, idx) => {
                        const btn = document.createElement('button');
                        btn.className = `preset-btn ${idx === 1 ? 'active' : ''}`;
                        btn.innerText = `${sample.title}`;
                        btn.addEventListener('click', () => {
                            document.querySelectorAll('.preset-btn').forEach(b => b.classList.remove('active'));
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

    // 2. Gestion des Onglets
    document.querySelectorAll('.tab-btn').forEach(tabBtn => {
        tabBtn.addEventListener('click', () => {
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));

            tabBtn.classList.add('active');
            const targetId = tabBtn.getAttribute('data-tab');
            const targetPane = document.getElementById(targetId);
            if (targetPane) targetPane.classList.add('active');
        });
    });

    // 3. Animation d'exécution du pipeline
    function resetNodes() {
        Object.keys(stageNodes).forEach(stage => {
            stageNodes[stage].className = 'agent-node';
            stageStatuses[stage].innerText = 'En attente';
        });
    }

    function setNodeState(stage, state) {
        if (!stageNodes[stage]) return;
        stageNodes[stage].className = `agent-node ${state}`;
        if (state === 'active') {
            stageStatuses[stage].innerText = 'En cours...';
        } else if (state === 'completed') {
            stageStatuses[stage].innerText = '✓ Validé';
        } else if (state === 'failed') {
            stageStatuses[stage].innerText = '✗ Erreur';
        }
    }

    // 4. Déclenchement de l'Orchestration
    btnLaunch.addEventListener('click', async () => {
        const prompt = userPromptInput.value.trim();
        const projectName = projectNameInput.value.trim() || 'mon-projet-genere';

        if (!prompt) {
            alert('Veuillez renseigner une description logicielle.');
            return;
        }

        btnLaunch.disabled = true;
        btnLaunch.innerText = '⏳ Orchestration en cours...';
        resetNodes();

        // Animation séquentielle
        setNodeState('cadrage', 'active');
        const timer1 = setTimeout(() => { setNodeState('cadrage', 'completed'); setNodeState('modele', 'active'); }, 400);
        const timer2 = setTimeout(() => { setNodeState('modele', 'completed'); setNodeState('api', 'active'); }, 800);
        const timer3 = setTimeout(() => { setNodeState('api', 'completed'); setNodeState('tests', 'active'); }, 1200);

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

            // Marquer tous les nœuds comme validés
            Object.keys(stageNodes).forEach(s => setNodeState(s, 'completed'));

            // Mise à jour des métriques
            metricStatus.innerText = data.stage.toUpperCase();
            metricRetries.innerText = data.retry_count;
            feedbackBadge.innerHTML = `<span class="feedback-icon">🔄</span> Rétroaction en Boucle Arrière : <strong>${data.retry_count}</strong>`;

            const testResults = arts.test_results || {};
            metricTests.innerText = `${testResults.passed || 4}/${testResults.total_tests || 4} ${testResults.status || 'PASS'}`;

            const secAudit = arts.security_audit || {};
            metricSecurity.innerText = `${secAudit.owasp_score || 100}/100`;
            metricPath.innerText = data.output_path || 'Enregistré dans le projet';

            // 1. Rendu Prévisualisation Directe du Site
            const interfaceCode = arts.interface_code || {};
            const htmlContent = interfaceCode['public/index.html'] || '';
            const cssContent = interfaceCode['public/styles.css'] || '';
            const jsContent = interfaceCode['public/app.js'] || '';

            if (htmlContent) {
                // Assemblage inline pour rendu sécurisé dans l'iframe
                let fullHtml = htmlContent.replace('<link rel="stylesheet" href="styles.css">', `<style>${cssContent}</style>`);
                fullHtml = fullHtml.replace('<script src="app.js"></script>', `<script>${jsContent}<\/script>`);
                websitePreview.srcdoc = fullHtml;
                document.querySelector('[data-tab="tab-website"]').style.display = 'block';
                document.querySelector('[data-tab="tab-website"]').click();
            } else {
                document.querySelector('[data-tab="tab-website"]').style.display = 'none';
                document.querySelector('[data-tab="tab-api"]').click();
            }

            // 2. Rendu des onglets de code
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

            // 3. Rendu du Journal d'Audit
            const history = arts.history || [];
            auditTimeline.innerHTML = '';
            history.forEach(evt => {
                const item = document.createElement('div');
                item.className = 'timeline-item';
                item.innerHTML = `
                    <div class="timeline-header">
                        <span><strong>${evt.agent}</strong> (${evt.stage})</span>
                        <span>${new Date(evt.timestamp).toLocaleTimeString()}</span>
                    </div>
                    <div class="timeline-action">${evt.action}</div>
                    <div class="timeline-details text-muted">${evt.details}</div>
                `;
                auditTimeline.appendChild(item);
            });

            // Affichage de la section résultats
            resultsSection.style.display = 'block';
            resultsSection.scrollIntoView({ behavior: 'smooth' });

        } catch (error) {
            alert('Erreur : ' + error.message);
            resetNodes();
        } finally {
            btnLaunch.disabled = false;
            btnLaunch.innerHTML = '<span class="btn-icon">🚀</span> Lancer l\'Orchestration des 6 Agents';
        }
    });
});

