import { $, $$, app, C, state } from "../runtime.js";

const notificationCategory = (...args) => app.notificationCategory(...args);
const notificationSymbol = (...args) => app.notificationSymbol(...args);
const role = (...args) => app.role(...args);

    function renderDashboard() {
        const isCompany = role() === "empresa";
        const firstName = isCompany
            ? state.profile?.razon_social || "tu empresa"
            : state.profile?.nombres || "de nuevo";
        $("#welcome-title").textContent = `Hola, ${firstName}`;
        $("#welcome-description").textContent = isCompany
            ? "Revisa el avance de tus convocatorias y procesos de selección."
            : "Continúa construyendo tu experiencia profesional.";
        $("#welcome-eyebrow").textContent = isCompany
            ? "Gestión de talento"
            : "Tu espacio de trabajo";

        const primary = $("#primary-action");
        delete primary.dataset.action;
        delete primary.dataset.targetView;
        if (!state.profile) {
            primary.innerHTML = `${C.icon("user")} Completar perfil`;
            primary.dataset.targetView = "perfil";
        } else if (isCompany) {
            primary.innerHTML = `${C.icon("plus")} Nueva convocatoria`;
            primary.dataset.action = "new-opening";
        } else {
            primary.innerHTML = `${C.icon("search")} Explorar oportunidades`;
            primary.dataset.targetView = "oportunidades";
        }

        const metrics = isCompany
            ? [
                ["Convocatorias", state.openings.length, "Total registradas"],
                ["Publicadas", state.openings.filter((x) => x.estado === "publicada").length, "Recibiendo candidatos"],
                ["Prácticas", state.practices.length, "Procesos iniciados"],
                ["No leídas", state.notifications.filter((x) => !x.leida).length, "Notificaciones"],
            ]
            : [
                ["Reputación", `${Math.round(state.profile?.score_reputacion || 0)}%`, "Perfil profesional"],
                ["Postulaciones", state.applications.length, "Procesos registrados"],
                ["Prácticas", state.practices.length, "Seguimiento activo"],
                ["Certificados", state.certificates.length, "Documentos emitidos"],
            ];
        $("#dashboard-metrics").innerHTML = metrics
            .map(
                ([label, value, note]) => `
                <div class="metric">
                    <span>${C.escapeHTML(label)}</span>
                    <strong>${C.escapeHTML(value)}</strong>
                    <small>${C.escapeHTML(note)}</small>
                </div>`
            )
            .join("");

        renderDashboardActivity();
        renderDashboardProgress();
        renderDashboardList();
    }

    function renderDashboardActivity() {
        const container = $("#dashboard-activity");
        const recent = state.notifications.slice(0, 4);
        if (!recent.length) {
            container.innerHTML = C.emptyState(
                "Aún no hay actividad",
                "Las novedades de tus procesos aparecerán aquí.",
                "activity"
            );
            return;
        }
        container.innerHTML = recent
            .map(
                (item) => `
                <div class="list-row">
                    <span class="row-mark">${notificationSymbol(item.tipo)}</span>
                    <span><strong>${C.escapeHTML(item.mensaje)}</strong><small>${C.escapeHTML(notificationCategory(item.tipo))}</small></span>
                    <span class="row-time">${C.escapeHTML(C.relativeTime(item.created_at))}</span>
                </div>`
            )
            .join("");
    }

    function renderDashboardProgress() {
        const panel = $("#dashboard-progress");
        if (role() === "empresa") {
            renderCompanyDashboardProgress(panel);
            return;
        }

        renderPracticanteDashboardProgress(panel);
    }

    function renderCompanyDashboardProgress(panel) {
        const verified = Boolean(state.profile?.verificada);
        const hasOpenings = state.openings.length > 0;
        const hasPublished = state.openings.some((x) => x.estado === "publicada");
        const score = [verified, hasOpenings, hasPublished].filter(Boolean).length / 3 * 100;
        renderDashboardProgressPanel(panel, "Preparación de la empresa", "Completa estos pasos para gestionar candidatos.", score, [
            [verified, "Empresa verificada"],
            [hasOpenings, "Primera convocatoria creada"],
            [hasPublished, "Convocatoria publicada"],
        ]);
    }

    function renderPracticanteDashboardProgress(panel) {
        const score = Math.round(state.profile?.score_reputacion || 0);
        const hasName = Boolean(state.profile?.nombres && state.profile?.apellidos);
        const hasSkills = Boolean(state.profile?.habilidades?.length);
        const verified = Boolean(state.profile?.identidad_verificada);
        renderDashboardProgressPanel(panel, "Fortaleza del perfil", "Un perfil completo mejora tus recomendaciones.", score, [
            [hasName, "Información personal"],
            [hasSkills, "Habilidades registradas"],
            [verified, "Identidad verificada"],
        ]);
    }

    function renderDashboardProgressPanel(panel, heading, description, score, checklist) {
        panel.innerHTML = `
            <h3>${heading}</h3>
            <p>${description}</p>
            <div class="score-value">${Math.round(score)}%</div>
            <div class="progress-line"><span style="width:${score}%"></span></div>
            <ul class="progress-checklist">${checklist
                .map(([complete, label]) => progressChecklistItem(complete, label))
                .join("")}</ul>`;
    }

    function progressChecklistItem(complete, label) {
        const className = complete ? "done" : "";
        const icon = complete ? C.icon("check") : "";
        return `<li class="${className}"><i>${icon}</i> ${label}</li>`;
    }

    function renderDashboardList() {
        const isCompany = role() === "empresa";
        const items = isCompany ? state.openings.slice(0, 5) : state.opportunities.slice(0, 5);
        const title = $("#dashboard-list-title");
        const description = $("#dashboard-list-description");
        const action = $("#dashboard-list-action");
        let headers;

        if (isCompany) {
            title.textContent = "Tus convocatorias";
            description.textContent = "Actividad actual de tus oportunidades.";
            action.textContent = "Administrar";
            action.dataset.targetView = "convocatorias";
            headers = ["Convocatoria", "Estado", "Fecha"];
        } else {
            title.textContent = "Oportunidades recientes";
            description.textContent = "Convocatorias disponibles para postular.";
            action.textContent = "Explorar";
            action.dataset.targetView = "oportunidades";
            headers = ["Convocatoria", "Habilidades", "Estado"];
        }

        $$("#dashboard-list-head th").forEach((th, index) => {
            th.textContent = headers[index];
        });
        const body = $("#dashboard-list-body");
        if (!items.length) {
            body.innerHTML = `<tr><td colspan="3">${dashboardEmptyState(isCompany)}</td></tr>`;
            return;
        }
        body.innerHTML = items.map((item) => dashboardListRow(item, isCompany)).join("");
    }

    function dashboardListRow(item, isCompany) {
        if (isCompany) {
            return `<tr><td><strong>${C.escapeHTML(item.titulo)}</strong><small>#${item.id}</small></td><td>${C.statusBadge(item.estado)}</td><td>${C.formatDate(item.fecha_publicacion)}</td></tr>`;
        }
        return `<tr><td><strong>${C.escapeHTML(item.titulo)}</strong><small>${C.escapeHTML(item.descripcion || "Sin descripción")}</small></td><td>${C.escapeHTML((item.habilidades_requeridas || []).slice(0, 2).join(", ") || "—")}</td><td>${C.statusBadge(item.estado)}</td></tr>`;
    }

    function dashboardEmptyState(isCompany) {
        if (isCompany) {
            return C.emptyState("Sin convocatorias", "Crea tu primera convocatoria para comenzar.", "briefcase");
        }
        return C.emptyState("Sin oportunidades", "No encontramos convocatorias publicadas.", "search");
    }

    function profileScoreValue(isCompany) {
        if (!isCompany) return `${Math.round(state.profile?.score_reputacion || 0)}%`;
        return state.profile?.verificada ? "Verificada" : "Pendiente";
    }

export const dashboardContext = {
    renderDashboard,
    renderDashboardActivity,
    renderDashboardProgress,
    renderCompanyDashboardProgress,
    renderPracticanteDashboardProgress,
    renderDashboardProgressPanel,
    progressChecklistItem,
    renderDashboardList,
    dashboardListRow,
    dashboardEmptyState,
    profileScoreValue,
};
