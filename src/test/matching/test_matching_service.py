"""I-13 - Isolated tests for the matching application service with doubles."""

from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock, call

from matching.application.matching_application_service import MatchingApplicationService
from recruitment.api import RecruitmentApi
from matching.domain.i_suggestion_repository import ISuggestionRepository
from profiles.api import ProfilesApi


class TestMatchingApplicationService(TestCase):
    """Checks results and interactions without touching real infrastructure."""

    def setUp(self):
        self.profiles = Mock(spec=ProfilesApi)
        self.recruitment = Mock(spec=RecruitmentApi)
        self.suggestion_repository = Mock(spec=ISuggestionRepository)
        self.matching_domain_service = Mock()

        self.intern = SimpleNamespace(id=17, skills=["python", "sql"])
        self.job_postings = [SimpleNamespace(id=31), SimpleNamespace(id=32)]
        self.result_1 = SimpleNamespace(
            job_posting_id=31,
            suggestion=SimpleNamespace(intern_id=17, job_posting_id=31),
        )
        self.result_2 = SimpleNamespace(
            job_posting_id=32,
            suggestion=SimpleNamespace(intern_id=17, job_posting_id=32),
        )
        self.results = [self.result_1, self.result_2]

        self.profiles.find_intern_by_user_id.return_value = self.intern
        self.recruitment.list_published_job_postings.return_value = self.job_postings
        self.matching_domain_service.filter_job_postings.return_value = self.results
        self.suggestion_repository.find_by_intern_id.return_value = []

        self.service = MatchingApplicationService(
            suggestion_repository=self.suggestion_repository,
            profiles=self.profiles,
            recruitment=self.recruitment,
            matching_domain_service=self.matching_domain_service,
        )

    def test_suggest_job_postings_returns_results_and_queries_dependencies(self):
        results = self.service.suggest_job_postings(user_id=5, threshold=65.0)

        self.assertIs(self.results, results)
        self.profiles.find_intern_by_user_id.assert_called_once_with(5)
        self.recruitment.list_published_job_postings.assert_called_once_with()
        self.matching_domain_service.filter_job_postings.assert_called_once_with(
            self.intern, self.job_postings, 65.0
        )
        self.suggestion_repository.save.assert_not_called()

    def test_calculate_for_intern_saves_each_suggestion_and_returns_results(self):
        results = self.service.calculate_for_intern(user_id=5)

        self.assertIs(self.results, results)
        self.profiles.find_intern_by_user_id.assert_called_once_with(5)
        self.recruitment.list_published_job_postings.assert_called_once_with()
        self.matching_domain_service.filter_job_postings.assert_called_once_with(
            self.intern, self.job_postings
        )
        self.suggestion_repository.save.assert_has_calls(
            [call(self.result_1.suggestion), call(self.result_2.suggestion)]
        )
        self.assertEqual(2, self.suggestion_repository.save.call_count)

    def test_calculate_for_intern_without_results_saves_nothing(self):
        self.matching_domain_service.filter_job_postings.return_value = []

        results = self.service.calculate_for_intern(user_id=5)

        self.assertEqual([], results)
        self.suggestion_repository.save.assert_not_called()

    def test_raises_if_the_intern_is_not_found(self):
        self.profiles.find_intern_by_user_id.return_value = None

        with self.assertRaisesRegex(ValueError, "Practicante no encontrado"):
            self.service.suggest_job_postings(user_id=404)

        self.profiles.find_intern_by_user_id.assert_called_once_with(404)
        self.recruitment.list_published_job_postings.assert_not_called()
        self.matching_domain_service.filter_job_postings.assert_not_called()

    def test_requires_the_three_repositories(self):
        service = MatchingApplicationService(
            profiles=self.profiles,
            recruitment=self.recruitment,
            matching_domain_service=self.matching_domain_service,
        )

        with self.assertRaisesRegex(RuntimeError, "suggestion repository"):
            service.suggest_job_postings(user_id=5)

        self.profiles.find_intern_by_user_id.assert_not_called()

    def test_bdd_calculate_for_intern_notifies_when_suggestions_exist(self):
        from shared.domain_events import SuggestionsCalculated

        # Dado un practicante con sugerencias compatibles y un bus de eventos
        event_bus = Mock()
        self.service.event_bus = event_bus

        # Cuando calcula su matching
        results = self.service.calculate_for_intern(user_id=5)

        # Entonces guarda las sugerencias y publica el evento SuggestionsCalculated
        self.assertEqual(2, len(results))
        event_bus.publish.assert_called_once_with(SuggestionsCalculated(user_id=5))

    def test_bdd_calculate_for_intern_does_not_notify_when_no_suggestions(self):
        # Dado un practicante sin sugerencias compatibles
        event_bus = Mock()
        self.service.event_bus = event_bus
        self.matching_domain_service.filter_job_postings.return_value = []

        # Cuando calcula su matching
        results = self.service.calculate_for_intern(user_id=5)

        # Entonces no se publica ningún evento de sugerencias
        self.assertEqual([], results)
        event_bus.publish.assert_not_called()

    def test_bdd_calculate_for_intern_tolerates_notification_failure(self):
        from shared.domain_events import InMemoryEventBus, SuggestionsCalculated

        # Dado un suscriptor que falla al manejar el evento
        bus = InMemoryEventBus()
        failing_handler = Mock(side_effect=RuntimeError("Notification service down"))
        bus.subscribe(SuggestionsCalculated, failing_handler)
        self.service.event_bus = bus

        # Cuando calcula su matching
        results = self.service.calculate_for_intern(user_id=5)

        # Entonces el cálculo de matching concluye normalmente sin propagar la excepción
        self.assertIs(self.results, results)
        failing_handler.assert_called_once()

    def test_bdd_two_consecutive_calculations_without_changes_notify_only_once(self):
        from shared.domain_events import SuggestionsCalculated

        # Dado un practicante sin sugerencias previas y un bus de eventos
        event_bus = Mock()
        self.service.event_bus = event_bus
        self.suggestion_repository.find_by_intern_id.side_effect = [
            [],
            [self.result_1.suggestion, self.result_2.suggestion],
        ]

        # Cuando calcula sus sugerencias dos veces seguidas sin cambios
        self.service.calculate_for_intern(user_id=5)
        self.service.calculate_for_intern(user_id=5)

        # Entonces solo se publica una notificación (la primera vez)
        event_bus.publish.assert_called_once_with(SuggestionsCalculated(user_id=5))

    def test_bdd_new_suggestion_appears_on_second_calculation_notifies_again(self):
        from shared.domain_events import SuggestionsCalculated

        # Dado un practicante que ya tenía la sugerencia 31 persistida
        event_bus = Mock()
        self.service.event_bus = event_bus
        self.suggestion_repository.find_by_intern_id.return_value = [
            self.result_1.suggestion
        ]

        # Cuando calcula y aparece una nueva sugerencia (convocatoria 32)
        self.service.calculate_for_intern(user_id=5)

        # Entonces sí publica nuevamente el evento SuggestionsCalculated
        event_bus.publish.assert_called_once_with(SuggestionsCalculated(user_id=5))


if __name__ == "__main__":
    import unittest

    unittest.main()
