import { $, app, C, state } from "../runtime.js";

const openPracticeDetail = (...args) => app.openPracticeDetail(...args);
const role = (...args) => app.role(...args);

    async function loadCertificates() {
        if (role() !== "practicante") return;
        const results = await Promise.all(
            state.practices.map(async (practice) => {
                try {
                    return await C.api(`/certificados/practica/${practice.id}`);
                } catch (error) {
                    if (error.status === 404) return null;
                    throw error;
                }
            })
        );
        state.certificates = results.filter(Boolean);
        renderCertificates();
    }

    function renderCertificates() {
        const list = $("#certificate-list");
        if (!state.certificates.length) {
            list.innerHTML = C.emptyState(
                "Sin certificados emitidos",
                "Cuando finalices una práctica aprobada, encontrarás aquí tu documento.",
                "certificate"
            );
            return;
        }
        list.innerHTML = state.certificates
            .map(
                (item) => `
                <article class="certificate-row">
                    <div><h3>Certificado de práctica #${item.practica_id}</h3><p>Código ${C.escapeHTML(item.codigo_qr?.valor || "—")}</p></div>
                    <div class="row-stat"><span>Estado</span>${C.statusBadge("verificada")}</div>
                    <div class="row-stat"><span>Referencia</span><strong>#${item.id}</strong></div>
                    <div class="table-actions">
                        <a class="button button-secondary button-small" href="${C.escapeHTML(C.apiUrl(item.documento?.url))}" target="_blank" rel="noopener">${C.icon("download")} PDF</a>
                        <a class="button button-secondary button-small" href="${C.escapeHTML(C.apiUrl(item.codigo_qr?.imagen_url))}" target="_blank" rel="noopener">${C.icon("eye")} QR</a>
                    </div>
                </article>`
            )
            .join("");
    }

    function certificateActionsHTML(certificate, practice, isCompany) {
        if (certificate) {
            return `<div class="table-actions" style="justify-content:flex-start">
                            <a class="button button-secondary button-small" href="${C.escapeHTML(C.apiUrl(certificate.documento?.url))}" target="_blank" rel="noopener">${C.icon("download")} Descargar PDF</a>
                            <a class="button button-secondary button-small" href="${C.escapeHTML(C.apiUrl(certificate.codigo_qr?.imagen_url))}" target="_blank" rel="noopener">${C.icon("eye")} Ver QR</a>
                           </div>`;
        }
        if (isCompany && practice.estado === "FINALIZADA") {
            return `<button class="button button-primary" data-issue-certificate="${practice.id}">${C.icon("certificate")} Emitir certificado</button>`;
        }
        return "";
    }

    async function issueCertificate(id, button) {
        C.setButtonLoading(button, true, "Emitiendo…");
        try {
            await C.api(`/certificados/${id}/emitir`, { method: "POST" });
            C.toast("Certificado emitido.");
            await openPracticeDetail(id);
        } catch (error) {
            C.toast(error.message, "error");
        } finally {
            C.setButtonLoading(button, false);
        }
    }

export const certificationContext = {
    loadCertificates,
    renderCertificates,
    certificateActionsHTML,
    issueCertificate,
};
