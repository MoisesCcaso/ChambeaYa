import { $, $$, app, C, pageMeta, state } from "../runtime.js";

const bindFilters = (...args) => app.bindFilters(...args);
const bindNotifications = (...args) => app.bindNotifications(...args);
const bindOpenings = (...args) => app.bindOpenings(...args);
const bindOpportunities = (...args) => app.bindOpportunities(...args);
const bindPractices = (...args) => app.bindPractices(...args);
const bindProfile = (...args) => app.bindProfile(...args);
const loadApplications = (...args) => app.loadApplications(...args);
const loadCertificates = (...args) => app.loadCertificates(...args);
const loadMatches = (...args) => app.loadMatches(...args);
const loadNotifications = (...args) => app.loadNotifications(...args);
const loadOpenings = (...args) => app.loadOpenings(...args);
const loadOpportunities = (...args) => app.loadOpportunities(...args);
const loadPractices = (...args) => app.loadPractices(...args);
const loadProfile = (...args) => app.loadProfile(...args);
const renderCertificates = (...args) => app.renderCertificates(...args);
const renderDashboard = (...args) => app.renderDashboard(...args);
const renderNotifications = (...args) => app.renderNotifications(...args);

    async function safeApi(path, fallback = null) {
        try {
            return await C.api(path);
        } catch (error) {
            if (error.status === 404) return fallback;
            throw error;
        }
    }

    function confirmAction(title, message, confirmLabel = "Confirmar", danger = false) {
        const dialog = $("#confirmation-dialog");
        const accept = $("#confirmation-accept");
        $("#confirmation-title").textContent = title;
        $("#confirmation-message").textContent = message;
        accept.textContent = confirmLabel;
        accept.className = `button ${danger ? "button-danger" : "button-primary"}`;

        return new Promise((resolve) => {
            let confirmed = false;
            const acceptAction = () => {
                confirmed = true;
                dialog.close();
            };
            const finish = () => {
                accept.removeEventListener("click", acceptAction);
                resolve(confirmed);
            };
            accept.addEventListener("click", acceptAction);
            dialog.addEventListener("close", finish, { once: true });
            dialog.showModal();
        });
    }

    function role() {
        return state.user?.tipo;
    }

    function profileName() {
        if (role() === "empresa") {
            return state.profile?.razon_social || "Mi empresa";
        }
        const fullName = [state.profile?.nombres, state.profile?.apellidos]
            .filter(Boolean)
            .join(" ");
        return fullName || "Mi perfil";
    }

    function profileInitials() {
        if (role() === "empresa") return C.initials(state.profile?.razon_social);
        return C.initials(state.profile?.nombres, state.profile?.apellidos);
    }

    function configureRole() {
        $$("[data-role]").forEach((element) => {
            element.hidden = element.dataset.role !== role();
        });
        $("#sidebar-role").textContent = role() === "empresa" ? "Empresa" : "Practicante";
        $("#topbar-email").textContent = state.user.email;
        updateIdentity();
    }

    function updateIdentity() {
        const name = profileName();
        const initials = profileInitials();
        $("#sidebar-name").textContent = name;
        $("#sidebar-avatar").textContent = initials;
        $("#topbar-avatar").textContent = initials;
    }

    function openSidebar() {
        $("#sidebar").classList.add("open");
        $("#sidebar-overlay").classList.add("visible");
    }

    function closeSidebar() {
        $("#sidebar").classList.remove("open");
        $("#sidebar-overlay").classList.remove("visible");
    }

    function navigate(view, updateHash = true) {
        if (
            !state.profile &&
            !["resumen", "perfil", "notificaciones"].includes(view)
        ) {
            view = "perfil";
            C.toast(
                role() === "empresa"
                    ? "Completa los datos de tu empresa antes de crear convocatorias."
                    : "Completa tu perfil antes de continuar.",
                "error"
            );
        }
        const panel = $(`[data-view-panel="${view}"]`);
        if (!panel || panel.hidden) return;
        $$(".app-view").forEach((item) => item.classList.toggle("active", item === panel));
        $$(".nav-item").forEach((item) => {
            item.classList.toggle("active", item.dataset.view === view);
        });
        const [title, context] = pageMeta[view] || ["ChambeaYa", "Panel"];
        $("#page-title").textContent = title;
        $("#page-context").textContent = context;
        if (updateHash) history.replaceState(null, "", `#${view}`);
        closeSidebar();
        window.scrollTo({ top: 0, behavior: "smooth" });

        if (view === "notificaciones") renderNotifications();
        if (view === "certificados") renderCertificates();
    }

    function loadingMarkup() {
        return `<div class="loading-rows"><div class="loading-line"></div><div class="loading-line"></div><div class="loading-line"></div></div>`;
    }

    function displayFileName(fileName) {
        return String(fileName || "Archivo").replace(/^[a-f0-9]{32}_/i, "");
    }

    function bindNavigation() {
        $$(".nav-item").forEach((button) =>
            button.addEventListener("click", () => navigate(button.dataset.view))
        );
        document.addEventListener("click", (event) => {
            const goView = event.target.closest("[data-go-view]");
            if (goView) navigate(goView.dataset.goView);

            const targetView = event.target.closest("[data-target-view]");
            if (targetView) navigate(targetView.dataset.targetView);
        });
        $("#menu-button").addEventListener("click", openSidebar);
        $("#sidebar-close").addEventListener("click", closeSidebar);
        $("#sidebar-overlay").addEventListener("click", closeSidebar);
    }

    function bindDialogs() {
        $$("[data-close-dialog]").forEach((button) => {
            button.addEventListener("click", () => {
                document.getElementById(button.dataset.closeDialog).close();
            });
        });
        $$(".app-dialog").forEach((dialog) => {
            dialog.addEventListener("click", (event) => {
                if (event.target === dialog) dialog.close();
            });
        });
    }

    function bindSession() {
        $("#logout-button").addEventListener("click", async () => {
            try {
                await C.api("/auth/logout", { method: "POST" });
            } finally {
                window.location.assign("/ingresar");
            }
        });
    }

    function bindEvents() {
        bindNavigation();
        bindProfile();
        bindOpportunities();
        bindFilters();
        bindOpenings();
        bindPractices();
        bindNotifications();
        bindDialogs();
        bindSession();
    }

    async function loadRoleData() {
        const shared = [loadNotifications()];
        if (state.profile) {
            shared.push(loadPractices());
            if (role() === "empresa") {
                shared.push(loadOpenings());
            } else {
                shared.push(loadOpportunities(), loadApplications(), loadMatches());
            }
        } else if (role() === "practicante") {
            shared.push(loadOpportunities());
        }
        await Promise.all(shared);
        if (role() === "practicante") await loadCertificates();
    }

    function showInitialView() {
        renderDashboard();
        $("#app-loading").hidden = true;
        $("#app-shell").hidden = false;
        const initialView = state.profile
            ? window.location.hash.slice(1) || "resumen"
            : "perfil";
        navigate(initialView, false);
        if (!state.profile) {
            C.toast(
                role() === "empresa"
                    ? "Completa la razón social y el RUC para habilitar las convocatorias."
                    : "Completa tus datos para habilitar todas las funciones."
            );
        }
    }

    async function initialize() {
        try {
            state.user = await C.api("/auth/me");
        } catch (error) {
            window.location.assign("/ingresar");
            return;
        }

        configureRole();
        bindEvents();
        await loadProfile();

        try {
            await loadRoleData();
        } catch (error) {
            C.toast(error.message, "error", 6500);
        }

        showInitialView();
    }

export const coreContext = {
    safeApi,
    confirmAction,
    role,
    profileName,
    profileInitials,
    configureRole,
    updateIdentity,
    openSidebar,
    closeSidebar,
    navigate,
    loadingMarkup,
    displayFileName,
    bindNavigation,
    bindDialogs,
    bindSession,
    bindEvents,
    loadRoleData,
    showInitialView,
    initialize,
};
