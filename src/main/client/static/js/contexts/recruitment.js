import { $, $$, app, C, state } from "../runtime.js";

const confirmAction = (...args) => app.confirmAction(...args);
const loadNotifications = (...args) => app.loadNotifications(...args);
const loadingMarkup = (...args) => app.loadingMarkup(...args);
const navigate = (...args) => app.navigate(...args);
const renderDashboard = (...args) => app.renderDashboard(...args);
const renderMatches = (...args) => app.renderMatches(...args);
const startPractice = (...args) => app.startPractice(...args);

    async function loadOpportunities(query = "") {
        const suffix = query ? `?q=${encodeURIComponent(query)}` : "";
        state.opportunities = await C.api(`/convocatorias${suffix}`);
        renderOpportunities();
    }

    async function loadApplications() {
        state.applications = await C.api("/postulaciones/me");
        renderApplications();
    }

    async function loadOpenings() {
        state.openings = await C.api("/convocatorias/mis");
        renderOpenings();
    }

    function renderOpportunities() {
        const list = $("#opportunity-list");
        if (!state.opportunities.length) {
            list.innerHTML = C.emptyState(
                "No encontramos resultados",
                "Prueba con otra palabra o vuelve más tarde.",
                "search"
            );
            $("#opportunity-detail").innerHTML = C.emptyState(
                "Sin convocatoria seleccionada",
                "Los detalles aparecerán aquí.",
                "briefcase"
            );
            return;
        }
        if (!state.selectedOpeningId || !state.opportunities.some((x) => x.id === state.selectedOpeningId)) {
            state.selectedOpeningId = state.opportunities[0].id;
        }
        list.innerHTML = state.opportunities
            .map(
                (item) => `
                <button class="result-item ${item.id === state.selectedOpeningId ? "active" : ""}" data-select-opening="${item.id}">
                    <h3>${C.escapeHTML(item.titulo)}</h3>
                    <p>Convocatoria #${item.id}</p>
                    <span class="mini-tags">${(item.habilidades_requeridas || [])
                        .slice(0, 3)
                        .map((skill) => `<span>${C.escapeHTML(skill)}</span>`)
                        .join("")}</span>
                </button>`
            )
            .join("");
        renderOpportunityDetail(state.selectedOpeningId);
    }

    function renderOpportunityDetail(id) {
        const item = state.opportunities.find((opening) => opening.id === Number(id));
        if (!item) return;
        const application = state.applications.find(
            (candidate) => candidate.convocatoria_id === item.id
        );
        const activeApplication =
            application && application.estado !== "cancelada" ? application : null;
        const applyLabel = application ? "Postular nuevamente" : "Postular ahora";
        $("#opportunity-detail").innerHTML = `
            <p class="eyebrow">Convocatoria activa</p>
            <h2>${C.escapeHTML(item.titulo)}</h2>
            <p class="detail-meta">Referencia #${item.id} · Publicada ${C.formatDate(item.fecha_publicacion)}</p>
            <div class="detail-block">
                <h3>Descripción</h3>
                <p>${C.escapeHTML(item.descripcion || "La empresa no añadió una descripción.")}</p>
            </div>
            <div class="detail-block">
                <h3>Habilidades requeridas</h3>
                <div class="mini-tags">${(item.habilidades_requeridas || [])
                    .map((skill) => `<span>${C.escapeHTML(skill)}</span>`)
                    .join("") || "<span>No especificadas</span>"}</div>
            </div>
            <div class="detail-block">
                <h3>Beneficios</h3>
                <ul>${(item.beneficios || [])
                    .map((benefit) => `<li>${C.escapeHTML(benefit)}</li>`)
                    .join("") || "<li>No especificados</li>"}</ul>
            </div>
            <div class="detail-actions">
                ${
                    activeApplication
                        ? `${C.statusBadge(activeApplication.estado)}`
                        : `<button class="button button-primary" data-apply-opening="${item.id}">${C.icon("send")} ${applyLabel}</button>`
                }
            </div>`;
    }

    function renderApplications() {
        const filtered =
            state.applicationFilter === "todas"
                ? state.applications
                : state.applications.filter((item) => item.estado === state.applicationFilter);
        const table = $("#applications-table");
        if (!filtered.length) {
            table.innerHTML = `<tr><td colspan="4">${C.emptyState(
                "No hay postulaciones",
                "Los procesos con este estado aparecerán aquí.",
                "send"
            )}</td></tr>`;
            return;
        }
        table.innerHTML = filtered
            .map(
                (item) => `
                    <tr>
                        <td><strong>${C.escapeHTML(item.convocatoria?.titulo || `Convocatoria #${item.convocatoria_id}`)}</strong><small>Postulación #${item.id}</small></td>
                        <td>${C.statusBadge(item.estado)}</td>
                        <td>#${item.convocatoria_id}</td>
                        <td class="align-right"><div class="table-actions">
                            ${item.estado === "pendiente" ? `<button class="table-action danger" data-cancel-application="${item.id}">${C.icon("x")} Retirar</button>` : ""}
                            ${item.estado === "cancelada" && item.convocatoria?.estado === "publicada" ? `<button class="table-action" data-reapply-opening="${item.convocatoria_id}">${C.icon("undo")} Volver a postular</button>` : ""}
                        </div></td>
                    </tr>`
            )
            .join("");
    }

    function renderOpenings() {
        const filtered =
            state.openingFilter === "todas"
                ? state.openings
                : state.openings.filter((item) => item.estado === state.openingFilter);
        const table = $("#openings-table");
        if (!filtered.length) {
            table.innerHTML = `<tr><td colspan="4">${C.emptyState(
                "Sin convocatorias",
                "Crea una convocatoria para empezar a recibir postulaciones.",
                "briefcase"
            )}</td></tr>`;
            return;
        }
        table.innerHTML = filtered
            .map(
                (item) => `
                    <tr>
                        <td><strong>${C.escapeHTML(item.titulo)}</strong><small>${C.escapeHTML((item.habilidades_requeridas || []).join(", ") || "Sin habilidades definidas")}</small></td>
                        <td>${C.statusBadge(item.estado)}</td>
                        <td>${C.formatDate(item.fecha_publicacion)}</td>
                        <td class="align-right"><div class="table-actions">
                            ${openingActionsHTML(item)}
                        </div></td>
                    </tr>`
            )
            .join("");
    }

    function openingActionsHTML(item) {
        const duplicate = `<button class="table-action" data-duplicate-opening="${item.id}">${C.icon("copy")} Duplicar</button>`;
        if (item.estado === "borrador") {
            return `<button class="table-action" data-edit-opening="${item.id}">${C.icon("edit")} Editar</button><button class="table-action" data-publish-opening="${item.id}">${C.icon("send")} Publicar</button>${duplicate}<button class="table-action danger" data-delete-opening="${item.id}">${C.icon("trash")} Eliminar</button>`;
        }
        if (item.estado === "publicada") {
            return `<button class="table-action" data-candidates-opening="${item.id}">${C.icon("users")} Candidatos</button><button class="table-action danger" data-close-opening="${item.id}">${C.icon("x")} Cerrar</button>${duplicate}`;
        }
        if (item.estado === "cerrada") {
            return `<button class="table-action" data-candidates-opening="${item.id}">${C.icon("users")} Candidatos</button><button class="table-action" data-reopen-opening="${item.id}">${C.icon("refresh")} Reabrir</button>${duplicate}`;
        }
        return duplicate;
    }

    async function applyToOpening(openingId, button) {
        C.setButtonLoading(button, true, "Postulando…");
        try {
            await C.api(`/postulaciones/convocatorias/${openingId}`, { method: "POST" });
            C.toast("Postulación registrada correctamente.");
            await loadApplications();
            renderOpportunities();
            renderMatches();
            renderDashboard();
        } catch (error) {
            C.toast(error.message, "error");
        } finally {
            C.setButtonLoading(button, false);
        }
    }

    async function cancelApplication(applicationId, button) {
        const confirmed = await confirmAction(
            "Retirar postulación",
            "La empresa dejará de considerarte en este proceso. Podrás volver a postular mientras la convocatoria siga publicada.",
            "Retirar postulación",
            true
        );
        if (!confirmed) return;
        C.setButtonLoading(button, true, "Retirando…");
        try {
            await C.api(`/postulaciones/${applicationId}/cancelar`, { method: "POST" });
            await loadApplications();
            renderOpportunities();
            renderMatches();
            renderDashboard();
            C.toast("Postulación retirada.");
        } catch (error) {
            C.toast(error.message, "error");
        } finally {
            C.setButtonLoading(button, false);
        }
    }

    function showOpeningDialog(opening = null) {
        if (!state.profile) {
            navigate("perfil");
            C.toast(
                "Primero guarda la razón social y un RUC válido de tu empresa.",
                "error"
            );
            return;
        }
        const form = $("#opening-form");
        form.reset();
        form.elements.id.value = opening?.id || "";
        form.elements.titulo.value = opening?.titulo || "";
        form.elements.descripcion.value = opening?.descripcion || "";
        form.elements.habilidades_requeridas.value = (
            opening?.habilidades_requeridas || []
        ).join(", ");
        form.elements.beneficios.value = (opening?.beneficios || []).join(", ");
        $("#opening-dialog-title").textContent = opening
            ? "Editar convocatoria"
            : "Nueva convocatoria";
        $("#opening-dialog").showModal();
    }

    async function changeOpeningState(id, action, button) {
        C.setButtonLoading(button, true);
        try {
            await C.api(`/convocatorias/${id}/${action}`, { method: "POST" });
            const messages = {
                publicar: "Convocatoria publicada.",
                cerrar: "Convocatoria cerrada.",
                reabrir: "Convocatoria reabierta.",
                duplicar: "Se creó una copia en borrador.",
            };
            C.toast(messages[action] || "Convocatoria actualizada.");
            await loadOpenings();
            renderDashboard();
        } catch (error) {
            C.toast(error.message, "error");
        } finally {
            C.setButtonLoading(button, false);
        }
    }

    async function deleteOpening(id, button) {
        const opening = state.openings.find((item) => item.id === Number(id));
        const confirmed = await confirmAction(
            "Eliminar borrador",
            `Se eliminará definitivamente “${opening?.titulo || "esta convocatoria"}”. Esta acción no se puede deshacer.`,
            "Eliminar borrador",
            true
        );
        if (!confirmed) return;
        C.setButtonLoading(button, true, "Eliminando…");
        try {
            await C.api(`/convocatorias/${id}`, { method: "DELETE" });
            await loadOpenings();
            renderDashboard();
            C.toast("Borrador eliminado.");
        } catch (error) {
            C.toast(error.message, "error");
        } finally {
            C.setButtonLoading(button, false);
        }
    }

    async function showCandidates(openingId) {
        const opening = state.openings.find((item) => item.id === Number(openingId));
        $("#candidates-title").textContent = opening?.titulo || "Postulaciones";
        $("#candidate-list").innerHTML = loadingMarkup();
        $("#candidates-dialog").dataset.openingId = openingId;
        if (!$("#candidates-dialog").open) $("#candidates-dialog").showModal();
        try {
            const candidates = await C.api(`/postulaciones/convocatorias/${openingId}`);
            renderCandidates(candidates);
        } catch (error) {
            $("#candidate-list").innerHTML = C.emptyState(
                "No se pudieron cargar",
                error.message,
                "alert"
            );
        }
    }

    function renderCandidates(candidates) {
        const list = $("#candidate-list");
        if (!candidates.length) {
            list.innerHTML = C.emptyState(
                "Aún no hay candidatos",
                "Las postulaciones aparecerán mientras la convocatoria esté publicada.",
                "users"
            );
            return;
        }
        list.innerHTML = candidates
            .map((item) => {
                const candidate = item.practicante || {};
                return `
                    <article class="candidate-row">
                        <span class="avatar">${C.escapeHTML(C.initials(candidate.nombres, candidate.apellidos))}</span>
                        <div>
                            <h3>${C.escapeHTML([candidate.nombres, candidate.apellidos].filter(Boolean).join(" ") || `Practicante #${item.practicante_id}`)}</h3>
                            <p>Reputación ${Math.round(candidate.score_reputacion || 0)}% · ${candidate.identidad_verificada ? "Identidad verificada" : "Identidad pendiente"}</p>
                            <div class="mini-tags">${(candidate.habilidades || [])
                                .slice(0, 5)
                                .map((skill) => `<span>${C.escapeHTML(skill)}</span>`)
                                .join("")}</div>
                        </div>
                        <div class="candidate-actions">
                            ${candidateActionsHTML(item)}
                        </div>
                    </article>`;
            })
            .join("");
    }

    function candidateActionsHTML(item) {
        const reconsider = `<button class="button button-secondary button-small" data-reconsider-candidate="${item.id}">${C.icon("undo")} Reconsiderar</button>`;
        if (item.estado === "pendiente") {
            return `<button class="button button-secondary button-small" data-reject-candidate="${item.id}">${C.icon("x")} Rechazar</button><button class="button button-primary button-small" data-select-candidate="${item.id}">${C.icon("check")} Seleccionar</button>`;
        }
        if (item.estado === "seleccionada" && !item.practica_iniciada) {
            return `${reconsider}<button class="button button-primary button-small" data-start-practice="${item.id}">${C.icon("clipboard")} Iniciar práctica</button>`;
        }
        if (item.estado === "rechazada") return reconsider;
        return C.statusBadge(item.estado);
    }

    async function candidateAction(applicationId, action, button) {
        C.setButtonLoading(button, true);
        try {
            await C.api(`/postulaciones/${applicationId}/${action}`, { method: "POST" });
            const messages = {
                seleccionar: "Candidato seleccionado.",
                rechazar: "Postulación rechazada.",
                reconsiderar: "La postulación volvió a estado pendiente.",
            };
            C.toast(messages[action] || "Postulación actualizada.");
            await showCandidates($("#candidates-dialog").dataset.openingId);
        } catch (error) {
            C.toast(error.message, "error");
        } finally {
            C.setButtonLoading(button, false);
        }
    }

    function bindOpportunities() {
        let searchTimer;
        $("#opportunity-search").addEventListener("input", (event) => {
            window.clearTimeout(searchTimer);
            searchTimer = window.setTimeout(async () => {
                $("#opportunity-list").innerHTML = loadingMarkup();
                try {
                    await loadOpportunities(event.target.value.trim());
                } catch (error) {
                    C.toast(error.message, "error");
                }
            }, 320);
        });
        $("#opportunity-list").addEventListener("click", (event) => {
            const item = event.target.closest("[data-select-opening]");
            if (!item) return;
            state.selectedOpeningId = Number(item.dataset.selectOpening);
            renderOpportunities();
        });
        document.addEventListener("click", (event) => {
            const apply = event.target.closest("[data-apply-opening]");
            if (apply) applyToOpening(Number(apply.dataset.applyOpening), apply);
        });
        $("#applications-table").addEventListener("click", (event) => {
            const cancel = event.target.closest("[data-cancel-application]");
            if (cancel) cancelApplication(cancel.dataset.cancelApplication, cancel);
            const reapply = event.target.closest("[data-reapply-opening]");
            if (reapply) applyToOpening(Number(reapply.dataset.reapplyOpening), reapply);
        });
        $("#recalculate-matches").addEventListener("click", async (event) => {
            C.setButtonLoading(event.currentTarget, true, "Actualizando…");
            try {
                state.matches = await C.api("/matching/calcular", { method: "POST" });
                renderMatches();
                await loadNotifications();
                C.toast("Recomendaciones actualizadas.");
            } catch (error) {
                C.toast(error.message, "error");
            } finally {
                C.setButtonLoading(event.currentTarget, false);
            }
        });
    }

    function bindFilters() {
        $("#application-filters").addEventListener("click", (event) => {
            const button = event.target.closest("[data-filter]");
            if (!button) return;
            $$("#application-filters button").forEach((item) =>
                item.classList.toggle("active", item === button)
            );
            state.applicationFilter = button.dataset.filter;
            renderApplications();
        });
        $("#opening-filters").addEventListener("click", (event) => {
            const button = event.target.closest("[data-filter]");
            if (!button) return;
            $$("#opening-filters button").forEach((item) =>
                item.classList.toggle("active", item === button)
            );
            state.openingFilter = button.dataset.filter;
            renderOpenings();
        });
    }

    function bindOpenings() {
        $("#new-opening-button").addEventListener("click", () => showOpeningDialog());
        $("#primary-action").addEventListener("click", (event) => {
            if (event.currentTarget.dataset.action === "new-opening") showOpeningDialog();
            else if (event.currentTarget.dataset.targetView) {
                navigate(event.currentTarget.dataset.targetView);
            }
        });
        $("#dashboard-list-action").addEventListener("click", (event) =>
            navigate(event.currentTarget.dataset.targetView)
        );
        $("#opening-form").addEventListener("submit", async (event) => {
            event.preventDefault();
            const form = event.currentTarget;
            const id = form.elements.id.value;
            const button = form.querySelector('[type="submit"]');
            C.setButtonLoading(button, true);
            try {
                const body = {
                    titulo: form.elements.titulo.value.trim(),
                    descripcion: form.elements.descripcion.value.trim(),
                    habilidades_requeridas: C.splitComma(
                        form.elements.habilidades_requeridas.value
                    ),
                    beneficios: C.splitComma(form.elements.beneficios.value),
                };
                await C.api(id ? `/convocatorias/${id}` : "/convocatorias", {
                    method: id ? "PUT" : "POST",
                    body,
                });
                $("#opening-dialog").close();
                C.toast(id ? "Convocatoria actualizada." : "Borrador creado.");
                await loadOpenings();
                renderDashboard();
            } catch (error) {
                C.toast(error.message, "error");
            } finally {
                C.setButtonLoading(button, false);
            }
        });
        $("#openings-table").addEventListener("click", (event) => {
            const edit = event.target.closest("[data-edit-opening]");
            if (edit) {
                showOpeningDialog(
                    state.openings.find((item) => item.id === Number(edit.dataset.editOpening))
                );
            }
            const publish = event.target.closest("[data-publish-opening]");
            if (publish) changeOpeningState(publish.dataset.publishOpening, "publicar", publish);
            const close = event.target.closest("[data-close-opening]");
            if (close) changeOpeningState(close.dataset.closeOpening, "cerrar", close);
            const reopen = event.target.closest("[data-reopen-opening]");
            if (reopen) changeOpeningState(reopen.dataset.reopenOpening, "reabrir", reopen);
            const duplicate = event.target.closest("[data-duplicate-opening]");
            if (duplicate) {
                changeOpeningState(
                    duplicate.dataset.duplicateOpening,
                    "duplicar",
                    duplicate
                );
            }
            const remove = event.target.closest("[data-delete-opening]");
            if (remove) deleteOpening(remove.dataset.deleteOpening, remove);
            const candidates = event.target.closest("[data-candidates-opening]");
            if (candidates) showCandidates(candidates.dataset.candidatesOpening);
        });
        $("#candidate-list").addEventListener("click", (event) => {
            const select = event.target.closest("[data-select-candidate]");
            if (select) candidateAction(select.dataset.selectCandidate, "seleccionar", select);
            const reject = event.target.closest("[data-reject-candidate]");
            if (reject) candidateAction(reject.dataset.rejectCandidate, "rechazar", reject);
            const reconsider = event.target.closest("[data-reconsider-candidate]");
            if (reconsider) {
                candidateAction(
                    reconsider.dataset.reconsiderCandidate,
                    "reconsiderar",
                    reconsider
                );
            }
            const start = event.target.closest("[data-start-practice]");
            if (start) startPractice(start.dataset.startPractice, start);
        });
    }

export const recruitmentContext = {
    loadOpportunities,
    loadApplications,
    loadOpenings,
    renderOpportunities,
    renderOpportunityDetail,
    renderApplications,
    renderOpenings,
    openingActionsHTML,
    applyToOpening,
    cancelApplication,
    showOpeningDialog,
    changeOpeningState,
    deleteOpening,
    showCandidates,
    renderCandidates,
    candidateActionsHTML,
    candidateAction,
    bindOpportunities,
    bindFilters,
    bindOpenings,
};
