import { $, app, C, state } from "../runtime.js";

const loadApplications = (...args) => app.loadApplications(...args);
const loadMatches = (...args) => app.loadMatches(...args);
const loadOpenings = (...args) => app.loadOpenings(...args);
const loadPractices = (...args) => app.loadPractices(...args);
const navigate = (...args) => app.navigate(...args);
const profileInitials = (...args) => app.profileInitials(...args);
const profileName = (...args) => app.profileName(...args);
const profileScoreValue = (...args) => app.profileScoreValue(...args);
const renderDashboard = (...args) => app.renderDashboard(...args);
const role = (...args) => app.role(...args);
const safeApi = (...args) => app.safeApi(...args);
const updateIdentity = (...args) => app.updateIdentity(...args);

    async function loadProfile() {
        state.profile = await safeApi("/perfil/me", null);
        state.studentSkills = [...(state.profile?.habilidades || [])];
        state.studentEducation = [...(state.profile?.formacion_educativa || [])];
        updateIdentity();
        renderProfile();
    }

    function renderProfile() {
        const summary = $("#profile-summary");
        const isCompany = role() === "empresa";
        summary.innerHTML = `
            <span class="avatar">${C.escapeHTML(profileInitials())}</span>
            <h3>${C.escapeHTML(profileName())}</h3>
            <p>${C.escapeHTML(state.user?.email || "")}</p>
            <div class="profile-score">
                <span>${isCompany ? "Estado de verificación" : "Reputación del perfil"}</span>
                <strong>${profileScoreValue(isCompany)}</strong>
            </div>`;

        if (isCompany) {
            const form = $("#company-profile-form");
            form.elements.razon_social.value = state.profile?.razon_social || "";
            form.elements.ruc.value = state.profile?.ruc || "";
        } else {
            const form = $("#student-profile-form");
            form.elements.nombres.value = state.profile?.nombres || "";
            form.elements.apellidos.value = state.profile?.apellidos || "";
            form.elements.dni.value = state.profile?.dni || "";
            form.elements.carnet_universitario.value =
                state.profile?.carnet_universitario || "";
            renderTags();
        }
    }

    function renderTags() {
        $("#skills-list").innerHTML = state.studentSkills
            .map(
                (value, index) =>
                    `<span class="tag">${C.escapeHTML(value)}<button type="button" data-remove-skill="${index}" aria-label="Quitar">${C.icon("x")}</button></span>`
            )
            .join("");
        $("#education-list").innerHTML = state.studentEducation
            .map(
                (value, index) =>
                    `<span class="tag">${C.escapeHTML(value)}<button type="button" data-remove-education="${index}" aria-label="Quitar">${C.icon("x")}</button></span>`
            )
            .join("");
    }

    function bindProfile() {
        $("#add-skill").addEventListener("click", () => {
            const input = $("#skill-input");
            const value = input.value.trim();
            if (value && !state.studentSkills.includes(value)) state.studentSkills.push(value);
            input.value = "";
            renderTags();
        });
        $("#add-education").addEventListener("click", () => {
            const input = $("#education-input");
            const value = input.value.trim();
            if (value && !state.studentEducation.includes(value)) state.studentEducation.push(value);
            input.value = "";
            renderTags();
        });
        $("#skills-list").addEventListener("click", (event) => {
            const button = event.target.closest("[data-remove-skill]");
            if (!button) return;
            state.studentSkills.splice(Number(button.dataset.removeSkill), 1);
            renderTags();
        });
        $("#education-list").addEventListener("click", (event) => {
            const button = event.target.closest("[data-remove-education]");
            if (!button) return;
            state.studentEducation.splice(Number(button.dataset.removeEducation), 1);
            renderTags();
        });

        $("#student-profile-form").addEventListener("submit", async (event) => {
            event.preventDefault();
            const form = event.currentTarget;
            const button = form.querySelector('[type="submit"]');
            C.setButtonLoading(button, true);
            const body = {
                nombres: form.elements.nombres.value.trim(),
                apellidos: form.elements.apellidos.value.trim(),
                dni: form.elements.dni.value.trim() || null,
                carnet_universitario:
                    form.elements.carnet_universitario.value.trim() || null,
                habilidades: state.studentSkills,
                formacion_educativa: state.studentEducation,
            };
            try {
                const wasMissing = !state.profile;
                await C.api("/perfil/me", { method: "PUT", body });
                if ((body.dni || body.carnet_universitario) && !state.profile?.identidad_verificada) {
                    await C.api("/perfil/me/identidad", {
                        method: "POST",
                        body: {
                            dni: body.dni,
                            carnet_universitario: body.carnet_universitario,
                        },
                    });
                }
                await loadProfile();
                if (wasMissing) {
                    await Promise.all([
                        loadPractices(),
                        loadApplications(),
                        loadMatches(),
                    ]);
                }
                C.toast("Perfil actualizado.");
                renderDashboard();
            } catch (error) {
                C.toast(error.message, "error");
            } finally {
                C.setButtonLoading(button, false);
            }
        });

        $("#company-profile-form").addEventListener("submit", async (event) => {
            event.preventDefault();
            const form = event.currentTarget;
            const button = form.querySelector('[type="submit"]');
            C.setButtonLoading(button, true);
            try {
                const wasMissing = !state.profile;
                await C.api("/perfil/me/empresa", {
                    method: "PUT",
                    body: {
                        razon_social: form.elements.razon_social.value.trim(),
                        ruc: form.elements.ruc.value.trim(),
                    },
                });
                await loadProfile();
                if (wasMissing) {
                    await Promise.all([loadOpenings(), loadPractices()]);
                }
                C.toast(
                    wasMissing
                        ? "Empresa registrada. Ya puedes crear convocatorias."
                        : "Datos de la empresa actualizados."
                );
                renderDashboard();
                if (wasMissing) navigate("convocatorias");
            } catch (error) {
                C.toast(error.message, "error");
            } finally {
                C.setButtonLoading(button, false);
            }
        });
    }

export const profileContext = {
    loadProfile,
    renderProfile,
    renderTags,
    bindProfile,
};
