import { app, C, state } from "../runtime.js";


    async function loadNotifications() {
        state.notifications = await C.api("/notificaciones");
        updateUnread();
        renderNotifications();
    }

    function updateUnread() {
        const unread = state.notifications.filter((item) => !item.leida).length;
        const sidebarCount = $("#sidebar-unread");
        const topbarCount = $("#topbar-unread");
        sidebarCount.textContent = unread > 99 ? "99+" : unread;
        sidebarCount.hidden = unread === 0;
        topbarCount.hidden = unread === 0;
    }

    function notificationSymbol(type) {
        if (type?.includes("CERTIFICADO")) return C.icon("certificate");
        if (type?.includes("EVALUACION")) return C.icon("clipboard");
        if (type?.includes("SUGERENCIAS")) return C.icon("sparkles");
        if (type?.includes("POSTULACION")) return C.icon("send");
        return C.icon("bell");
    }

    function notificationCategory(type) {
        if (type?.includes("CERTIFICADO")) return "Certificación";
        if (type?.includes("EVALUACION")) return "Evaluación";
        if (type?.includes("SUGERENCIAS")) return "Matching";
        if (type?.includes("POSTULACION")) return "Postulación";
        return "Actividad";
    }

    function renderNotifications() {
        const list = $("#notification-list");
        if (!state.notifications.length) {
            list.innerHTML = C.emptyState(
                "Todo está al día",
                "No tienes notificaciones por revisar.",
                "bell"
            );
            return;
        }
        list.innerHTML = state.notifications
            .map(
                (item) => `
                <article class="notification-row ${item.leida ? "" : "unread"}" data-notification-id="${item.id}">
                    <span class="row-mark">${notificationSymbol(item.tipo)}</span>
                    <div><h3>${C.escapeHTML(item.mensaje)}</h3><p>${C.escapeHTML(notificationCategory(item.tipo))}</p></div>
                    <time>${C.escapeHTML(C.relativeTime(item.created_at))}</time>
                </article>`
            )
            .join("");
    }

    async function markNotification(id) {
        const item = state.notifications.find((notification) => notification.id === Number(id));
        if (!item || item.leida) return;
        try {
            await C.api(`/notificaciones/${id}/leer`, { method: "PUT" });
            item.leida = true;
            updateUnread();
            renderNotifications();
        } catch (error) {
            C.toast(error.message, "error");
        }
    }

    function bindNotifications() {
        $("#notification-list").addEventListener("click", (event) => {
            const row = event.target.closest("[data-notification-id]");
            if (row) markNotification(row.dataset.notificationId);
        });
        $("#mark-all-read").addEventListener("click", async (event) => {
            C.setButtonLoading(event.currentTarget, true);
            try {
                await C.api("/notificaciones/leer-todas", { method: "PUT" });
                state.notifications.forEach((item) => {
                    item.leida = true;
                });
                updateUnread();
                renderNotifications();
                C.toast("Notificaciones actualizadas.");
            } catch (error) {
                C.toast(error.message, "error");
            } finally {
                C.setButtonLoading(event.currentTarget, false);
            }
        });
    }

export const notificationsContext = {
    loadNotifications,
    updateUnread,
    notificationSymbol,
    notificationCategory,
    renderNotifications,
    markNotification,
    bindNotifications,
};
