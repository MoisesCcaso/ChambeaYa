const C = window.Chambea;
const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

const state = {
    user: null,
    profile: null,
    opportunities: [],
    matches: [],
    applications: [],
    openings: [],
    practices: [],
    notifications: [],
    certificates: [],
    studentSkills: [],
    studentEducation: [],
    applicationFilter: "todas",
    openingFilter: "todas",
    selectedOpeningId: null,
    currentPracticeId: null,
};

const pageMeta = {
    resumen: ["Resumen", "Panel personal"],
    perfil: ["Mi perfil", "Configuración"],
    oportunidades: ["Oportunidades", "Explorar"],
    sugerencias: ["Para ti", "Matching"],
    postulaciones: ["Mis postulaciones", "Seguimiento"],
    convocatorias: ["Convocatorias", "Selección"],
    practicas: ["Prácticas", "Seguimiento"],
    certificados: ["Certificados", "Documentos"],
    notificaciones: ["Notificaciones", "Actividad"],
};

const app = {};
export { C, $, $$, app, pageMeta, state };
