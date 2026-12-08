import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from notifications.application.notification_event_handler import NotificationEventHandler
from notifications.domain.notification import Notification
from shared.domain_events import (
    CandidateReconsidered,
    CandidateRejected,
    CandidateSelected,
    CertificateIssued,
    InMemoryEventBus,
    InternshipEvaluated,
    SuggestionsCalculated,
)


class TestNotificationEventHandler(unittest.TestCase):
    def setUp(self):
        self.notification_service = Mock()
        self.profiles = Mock()
        self.profiles.find_intern_by_id.return_value = SimpleNamespace(id=10, user_id=200)
        self.bus = InMemoryEventBus()
        self.handler = NotificationEventHandler(self.notification_service, self.profiles)
        self.handler.register(self.bus)

    def test_bdd_handles_recruitment_events_with_notification_constants(self):
        # Dado un manejador suscrito al bus de eventos y un practicante con user_id=200
        # Cuando se publican los eventos CandidateSelected, CandidateRejected y CandidateReconsidered
        self.bus.publish(CandidateSelected(job_application_id=1, intern_id=10))
        self.bus.publish(CandidateRejected(job_application_id=2, intern_id=10))
        self.bus.publish(CandidateReconsidered(job_application_id=3, intern_id=10))

        # Entonces crea las notificaciones usando las constantes de Notification
        self.notification_service.create_notification.assert_any_call(
            recipient_user_id=200,
            notification_type=Notification.TYPE_JOB_APPLICATION_SELECTED,
            message="Has sido seleccionado para una convocatoria",
            metadata={"postulacion_id": 1},
        )
        self.notification_service.create_notification.assert_any_call(
            recipient_user_id=200,
            notification_type=Notification.TYPE_JOB_APPLICATION_REJECTED,
            message="Tu postulación no fue seleccionada",
            metadata={"postulacion_id": 2},
        )
        self.notification_service.create_notification.assert_any_call(
            recipient_user_id=200,
            notification_type=Notification.TYPE_JOB_APPLICATION_RECONSIDERED,
            message="La empresa volvió a considerar tu postulación",
            metadata={"postulacion_id": 3},
        )

    def test_bdd_handles_internship_certificate_and_matching_events(self):
        # Dado un practicante con user_id=200
        # Cuando se publican InternshipEvaluated, CertificateIssued y SuggestionsCalculated
        self.bus.publish(InternshipEvaluated(internship_id=7, intern_id=10))
        self.bus.publish(CertificateIssued(internship_id=7, intern_id=10))
        self.bus.publish(SuggestionsCalculated(user_id=200))

        # Entonces resuelve el destinatario y crea cada notificación con su tipo constante
        self.notification_service.create_notification.assert_any_call(
            recipient_user_id=200,
            notification_type=Notification.TYPE_EVALUATION_AVAILABLE,
            message="Tu práctica tiene una nueva evaluación disponible",
            metadata={"practica_id": 7},
        )
        self.notification_service.create_notification.assert_any_call(
            recipient_user_id=200,
            notification_type=Notification.TYPE_CERTIFICATE_ISSUED,
            message="Tu certificado digital ha sido emitido",
            metadata={"practica_id": 7},
        )
        self.notification_service.create_notification.assert_any_call(
            recipient_user_id=200,
            notification_type=Notification.TYPE_NEW_SUGGESTIONS,
            message="Nuevas sugerencias de convocatorias disponibles",
        )

    def test_bdd_event_bus_logs_handler_errors_instead_of_passing_silently(self):
        # Dado un suscriptor que lanza una excepción al procesar un evento
        self.notification_service.create_notification.side_effect = RuntimeError("DB failure")

        # Cuando se publica el evento en el bus
        with patch("shared.domain_events.logger.exception") as mock_log:
            self.bus.publish(SuggestionsCalculated(user_id=200))

        # Entonces registra la excepción con logger.exception y no propaga el fallo
        mock_log.assert_called_once()


if __name__ == "__main__":
    unittest.main()
