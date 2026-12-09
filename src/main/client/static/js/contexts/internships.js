import { $, app, C, state } from "../runtime.js";

const certificateActionsHTML = (...args) => app.certificateActionsHTML(...args);
const confirmAction = (...args) => app.confirmAction(...args);
const displayFileName = (...args) => app.displayFileName(...args);
const issueCertificate = (...args) => app.issueCertificate(...args);
const loadingMarkup = (...args) => app.loadingMarkup(...args);
const renderDashboard = (...args) => app.renderDashboard(...args);
const role = (...args) => app.role(...args);
const safeApi = (...args) => app.safeApi(...args);

    async function loadPractices() {
        state.practices = await C.api("/practicas");
        renderPractices();
    }

    function practiceTitle(practice) {
        if (role() === "practicante") {
            const application = state.applications.find(
                (item) => item.id === practice.postulacion_id
            );
            return application?.convocatoria?.titulo || `Práctica #${practice.id}`;
        }
        return `Práctica #${practice.id}`;
    }

    function renderPractices() {
        const list = $("#practice-list");
        if (!state.practices.length) {
            list.innerHTML = C.emptyState(
                "Aún no hay prácticas",
                role() === "empresa"
                    ? "Inicia una práctica desde un candidato seleccionado."
                    : "Tu práctica aparecerá cuando una empresa inicie el proceso.",
                "clipboard"
            );
            return;
        }
        list.innerHTML = state.practices
            .map(
                (item) => `
                <article class="practice-row">
                    <div><h3>${C.escapeHTML(practiceTitle(item))}</h3><p>Postulación #${item.postulacion_id}</p></div>
                    <div class="row-stat"><span>Estado</span>${C.statusBadge(item.estado)}</div>
                    <div class="row-stat"><span>Referencia</span><strong>#${item.id}</strong></div>
                    <button class="button button-secondary button-small" data-view-practice="${item.id}">${C.icon("eye")} Ver seguimiento</button>
                </article>`
            )
            .join("");
    }

    async function startPractice(applicationId, button) {
        C.setButtonLoading(button, true, "Iniciando…");
        try {
            await C.api("/practicas", {
                method: "POST",
                body: { postulacion_id: Number(applicationId) },
            });
            C.toast("Práctica iniciada correctamente.");
            $("#candidates-dialog").close();
            await loadPractices();
            renderDashboard();
        } catch (error) {
            C.toast(error.message, "error");
        } finally {
            C.setButtonLoading(button, false);
        }
    }

    async function openPracticeDetail(practiceId) {
        const practice = state.practices.find((item) => item.id === Number(practiceId));
        if (!practice) return;
        state.currentPracticeId = practice.id;
        $("#practice-dialog-title").textContent = practiceTitle(practice);
        $("#practice-detail").innerHTML = loadingMarkup();
        if (!$("#practice-dialog").open) $("#practice-dialog").showModal();
        try {
            const [deliverables, evaluations, certificate] = await Promise.all([
                C.api(`/practicas/${practice.id}/entregables`),
                C.api(`/practicas/${practice.id}/evaluaciones`),
                safeApi(`/certificados/practica/${practice.id}`, null),
            ]);
            renderPracticeDetail(practice, deliverables, evaluations, certificate);
        } catch (error) {
            $("#practice-detail").innerHTML = C.emptyState(
                "No se pudo cargar el seguimiento",
                error.message,
                "alert"
            );
        }
    }

    function renderPracticeDetail(practice, deliverables, evaluations, certificate) {
        const isCompany = role() === "empresa";
        const canModify = practice.estado === "EN_CURSO";
        const deliverablesMarkup = renderDeliverables(deliverables, isCompany, canModify);
        const evaluationsMarkup = renderEvaluations(evaluations, isCompany, canModify);
        const deliverableFormMarkup = !isCompany && canModify
            ? `<form class="inline-form" id="deliverable-form">
                <label class="field"><span>Subir archivo</span><input type="file" name="archivo" accept=".pdf,.doc,.docx,.zip" required></label>
                <button class="button button-primary" type="submit">${C.icon("upload")} Subir entregable</button>
               </form>`
            : "";
        const evaluationFormMarkup = isCompany && canModify
            ? `<form class="inline-form" id="evaluation-form">
                <label class="field"><span>Puntaje</span><input type="number" name="puntaje" min="0" max="100" required></label>
                <button class="button button-primary" type="submit">${C.icon("check")} Registrar evaluación</button>
               </form>`
            : "";
        const finishPracticeMarkup = isCompany && canModify
            ? `<div style="margin-top:18px"><button class="button button-secondary" data-finish-practice="${practice.id}">${C.icon("check")} Finalizar práctica</button></div>`
            : "";
        $("#practice-detail").innerHTML = `
            <section class="practice-detail-section">
                <div class="section-heading">
                    <div><h3>Estado general</h3><p>Práctica #${practice.id} · Postulación #${practice.postulacion_id}</p></div>
                    ${C.statusBadge(practice.estado)}
                </div>
            </section>
            <section class="practice-detail-section">
                <h3>Entregables</h3>
                ${deliverablesMarkup}
                ${deliverableFormMarkup}
            </section>
            <section class="practice-detail-section">
                <h3>Evaluaciones</h3>
                ${evaluationsMarkup}
                ${evaluationFormMarkup}
            </section>
            <section class="practice-detail-section">
                <div class="section-heading">
                    <div><h3>Certificación</h3><p>${certificate ? "El documento digital ya está disponible." : "Se habilita después de finalizar una práctica aprobada."}</p></div>
                </div>
                ${certificateActionsHTML(certificate, practice, isCompany)}
                ${finishPracticeMarkup}
            </section>`;

        $("#deliverable-form")?.addEventListener("submit", submitDeliverable);
        $("#evaluation-form")?.addEventListener("submit", submitEvaluation);
    }

    function renderDeliverables(deliverables, isCompany, canModify) {
        if (!deliverables.length) {
            return `<p class="muted">Aún no se registraron entregables.</p>`;
        }
        return deliverables.map((item) => {
            let deleteAction = "";
            if (!isCompany && canModify) {
                deleteAction = `<button class="table-action danger" data-delete-deliverable="${item.id}">${C.icon("trash")} Eliminar</button>`;
            }
            return `<div class="timeline-row">
                <span><strong>${C.escapeHTML(displayFileName(item.archivo))}</strong><small>${C.formatDate(item.fecha_subida, true)}</small></span>
                <div class="table-actions">
                    <a class="text-link" href="${C.escapeHTML(C.apiUrl(item.archivo_url))}" target="_blank" rel="noopener">${C.icon("download")} Descargar</a>
                    ${deleteAction}
                </div>
            </div>`;
        }).join("");
    }

    function renderEvaluations(evaluations, isCompany, canModify) {
        if (!evaluations.length) {
            return `<p class="muted">Aún no se registraron evaluaciones.</p>`;
        }
        return evaluations.map((item) => {
            const status = item.aprobada ? "verificada" : "rechazada";
            let deleteAction = "";
            if (isCompany && canModify) {
                deleteAction = `<button class="table-action danger" data-delete-evaluation="${item.id}">${C.icon("trash")} Eliminar</button>`;
            }
            return `<div class="timeline-row">
                <span><strong>${item.puntaje} / 100</strong><small>${C.formatDate(item.fecha_evaluacion, true)}</small></span>
                <div class="table-actions">
                    ${C.statusBadge(status)}
                    ${deleteAction}
                </div>
            </div>`;
        }).join("");
    }

    async function submitDeliverable(event) {
        event.preventDefault();
        const button = event.currentTarget.querySelector("button");
        C.setButtonLoading(button, true, "Subiendo…");
        try {
            await C.api(`/practicas/${state.currentPracticeId}/entregables`, {
                method: "POST",
                body: new FormData(event.currentTarget),
            });
            C.toast("Entregable registrado.");
            await openPracticeDetail(state.currentPracticeId);
        } catch (error) {
            C.toast(error.message, "error");
        } finally {
            C.setButtonLoading(button, false);
        }
    }

    async function submitEvaluation(event) {
        event.preventDefault();
        const button = event.currentTarget.querySelector("button");
        C.setButtonLoading(button, true);
        try {
            await C.api(`/practicas/${state.currentPracticeId}/evaluar`, {
                method: "POST",
                body: { puntaje: event.currentTarget.elements.puntaje.value },
            });
            C.toast("Evaluación registrada.");
            await openPracticeDetail(state.currentPracticeId);
        } catch (error) {
            C.toast(error.message, "error");
        } finally {
            C.setButtonLoading(button, false);
        }
    }

    async function deleteDeliverable(id, button) {
        const confirmed = await confirmAction(
            "Eliminar entregable",
            "El archivo y su registro se eliminarán de esta práctica.",
            "Eliminar entregable",
            true
        );
        if (!confirmed) return;
        C.setButtonLoading(button, true, "Eliminando…");
        try {
            await C.api(
                `/practicas/${state.currentPracticeId}/entregables/${id}`,
                { method: "DELETE" }
            );
            C.toast("Entregable eliminado.");
            await openPracticeDetail(state.currentPracticeId);
        } catch (error) {
            C.toast(error.message, "error");
        } finally {
            C.setButtonLoading(button, false);
        }
    }

    async function deleteEvaluation(id, button) {
        const confirmed = await confirmAction(
            "Eliminar evaluación",
            "El puntaje se eliminará del historial de esta práctica.",
            "Eliminar evaluación",
            true
        );
        if (!confirmed) return;
        C.setButtonLoading(button, true, "Eliminando…");
        try {
            await C.api(
                `/practicas/${state.currentPracticeId}/evaluaciones/${id}`,
                { method: "DELETE" }
            );
            C.toast("Evaluación eliminada.");
            await openPracticeDetail(state.currentPracticeId);
        } catch (error) {
            C.toast(error.message, "error");
        } finally {
            C.setButtonLoading(button, false);
        }
    }

    async function finishPractice(id, button) {
        C.setButtonLoading(button, true);
        try {
            await C.api(`/practicas/${id}/finalizar`, { method: "POST" });
            C.toast("Práctica finalizada.");
            await loadPractices();
            await openPracticeDetail(id);
            renderDashboard();
        } catch (error) {
            C.toast(error.message, "error");
        } finally {
            C.setButtonLoading(button, false);
        }
    }

    function bindPractices() {
        $("#practice-list").addEventListener("click", (event) => {
            const button = event.target.closest("[data-view-practice]");
            if (button) openPracticeDetail(button.dataset.viewPractice);
        });
        $("#practice-detail").addEventListener("click", (event) => {
            const finish = event.target.closest("[data-finish-practice]");
            if (finish) finishPractice(finish.dataset.finishPractice, finish);
            const issue = event.target.closest("[data-issue-certificate]");
            if (issue) issueCertificate(issue.dataset.issueCertificate, issue);
            const deliverable = event.target.closest("[data-delete-deliverable]");
            if (deliverable) {
                deleteDeliverable(deliverable.dataset.deleteDeliverable, deliverable);
            }
            const evaluation = event.target.closest("[data-delete-evaluation]");
            if (evaluation) {
                deleteEvaluation(evaluation.dataset.deleteEvaluation, evaluation);
            }
        });
    }

export const internshipsContext = {
    loadPractices,
    practiceTitle,
    renderPractices,
    startPractice,
    openPracticeDetail,
    renderPracticeDetail,
    renderDeliverables,
    renderEvaluations,
    submitDeliverable,
    submitEvaluation,
    deleteDeliverable,
    deleteEvaluation,
    finishPractice,
    bindPractices,
};
