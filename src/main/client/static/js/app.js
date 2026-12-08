import { app } from "./runtime.js";
import { coreContext } from "./contexts/core.js";
import { dashboardContext } from "./contexts/dashboard.js";
import { profileContext } from "./contexts/profile.js";
import { recruitmentContext } from "./contexts/recruitment.js";
import { matchingContext } from "./contexts/matching.js";
import { internshipsContext } from "./contexts/internships.js";
import { certificationContext } from "./contexts/certification.js";
import { notificationsContext } from "./contexts/notifications.js";

Object.assign(
    app,
    coreContext,
    dashboardContext,
    profileContext,
    recruitmentContext,
    matchingContext,
    internshipsContext,
    certificationContext,
    notificationsContext,
);
app.initialize();
