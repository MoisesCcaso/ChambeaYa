from notifications.domain.notification import Notification
from shared.domain_events import (
    CandidateReconsidered,
    CandidateRejected,
    CandidateSelected,
    CertificateIssued,
    InternshipEvaluated,
    SuggestionsCalculated,
)


class NotificationEventHandler:
    """Subscribes to domain events from other contexts and creates notifications."""

    def __init__(self, notification_service, profiles):
        self.notification_service = notification_service
        self.profiles = profiles

    def register(self, event_bus):
        event_bus.subscribe(CandidateSelected, self.on_candidate_selected)
        event_bus.subscribe(CandidateRejected, self.on_candidate_rejected)
        event_bus.subscribe(CandidateReconsidered, self.on_candidate_reconsidered)
        event_bus.subscribe(InternshipEvaluated, self.on_internship_evaluated)
        event_bus.subscribe(CertificateIssued, self.on_certificate_issued)
        event_bus.subscribe(SuggestionsCalculated, self.on_suggestions_calculated)

    def on_candidate_selected(self, event):
        self._notify_intern(
            event.intern_id,
            Notification.TYPE_JOB_APPLICATION_SELECTED,
            "Has sido seleccionado para una convocatoria",
            {"postulacion_id": event.job_application_id},
        )

    def on_candidate_rejected(self, event):
        self._notify_intern(
            event.intern_id,
            Notification.TYPE_JOB_APPLICATION_REJECTED,
            "Tu postulación no fue seleccionada",
            {"postulacion_id": event.job_application_id},
        )

    def on_candidate_reconsidered(self, event):
        self._notify_intern(
            event.intern_id,
            Notification.TYPE_JOB_APPLICATION_RECONSIDERED,
            "La empresa volvió a considerar tu postulación",
            {"postulacion_id": event.job_application_id},
        )

    def on_internship_evaluated(self, event):
        self._notify_intern(
            event.intern_id,
            Notification.TYPE_EVALUATION_AVAILABLE,
            "Tu práctica tiene una nueva evaluación disponible",
            {"practica_id": event.internship_id},
        )

    def on_certificate_issued(self, event):
        self._notify_intern(
            event.intern_id,
            Notification.TYPE_CERTIFICATE_ISSUED,
            "Tu certificado digital ha sido emitido",
            {"practica_id": event.internship_id},
        )

    def on_suggestions_calculated(self, event):
        self.notification_service.create_notification(
            recipient_user_id=event.user_id,
            notification_type=Notification.TYPE_NEW_SUGGESTIONS,
            message="Nuevas sugerencias de convocatorias disponibles",
        )

    def _notify_intern(self, intern_id, notification_type, message, metadata):
        if not intern_id or self.profiles is None:
            return
        intern = self.profiles.find_intern_by_id(intern_id)
        user_id = getattr(intern, "user_id", None)
        if not user_id:
            return
        self.notification_service.create_notification(
            recipient_user_id=user_id,
            notification_type=notification_type,
            message=message,
            metadata=metadata,
        )
