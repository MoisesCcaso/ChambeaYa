import { app, C, state } from "../runtime.js";


    async function loadMatches() {
        state.matches = await C.api("/matching/sugerencias");
        renderMatches();
    }

    function renderMatches() {
        const list = $("#match-list");
        if (!state.matches.length) {
            list.innerHTML = C.emptyState(
                "Aún no hay recomendaciones",
                "Añade habilidades a tu perfil o actualiza el cálculo.",
                "sparkles"
            );
            return;
        }
        list.innerHTML = state.matches
            .map((match) => {
                const opening = match.convocatoria || {};
                const application = state.applications.find(
                    (item) =>
                        item.convocatoria_id === match.convocatoria_id &&
                        item.estado !== "cancelada"
                );
                return `
                    <article class="match-row">
                        <span class="match-score">${Math.round(match.score_compatibilidad)}%</span>
                        <div class="match-main">
                            <h3>${C.escapeHTML(opening.titulo || `Convocatoria #${match.convocatoria_id}`)}</h3>
                            <p>${C.escapeHTML(opening.descripcion || "Oportunidad recomendada según tus habilidades.")}</p>
                            <span class="mini-tags">${(opening.beneficios || [])
                                .slice(0, 2)
                                .map((item) => `<span>${C.escapeHTML(item)}</span>`)
                                .join("")}</span>
                        </div>
                        <div class="match-skills">
                            <span>Coincidencias</span>
                            <div class="mini-tags">${(match.habilidades_coincidentes || [])
                                .map((item) => `<span>${C.escapeHTML(item)}</span>`)
                                .join("") || "<span>Perfil general</span>"}</div>
                        </div>
                        ${
                            application
                                ? C.statusBadge(application.estado)
                                : `<button class="button button-secondary button-small" data-apply-opening="${match.convocatoria_id}">${C.icon("send")} Postular</button>`
                        }
                    </article>`;
            })
            .join("");
    }

export const matchingContext = {
    loadMatches,
    renderMatches,
};
