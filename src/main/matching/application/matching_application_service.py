from matching.domain.matching_domain_service import MatchingDomainService
from shared.domain_events import SuggestionsCalculated
from shared.errors import ForbiddenError


class MatchingApplicationService:
    def __init__(self, suggestion_repository=None, profiles=None,
                 recruitment=None, matching_domain_service=None, event_bus=None):
        self.suggestion_repository = suggestion_repository
        self.profiles = profiles
        self.recruitment = recruitment
        self.matching_domain_service = matching_domain_service or MatchingDomainService()
        self.event_bus = event_bus

    def suggest_job_postings(self, user_id, threshold=50.0):
        self._require_repositories()

        intern = self.profiles.find_intern_by_user_id(user_id)
        if intern is None:
            raise ForbiddenError("Practicante no encontrado")

        job_postings = self.recruitment.list_published_job_postings()
        return self.matching_domain_service.filter_job_postings(intern, job_postings, threshold)

    def calculate_for_intern(self, user_id):
        self._require_repositories()

        intern = self.profiles.find_intern_by_user_id(user_id)
        if intern is None:
            raise ForbiddenError("Practicante no encontrado")

        existing = self.suggestion_repository.find_by_intern_id(intern.id) or []
        existing_job_posting_ids = {s.job_posting_id for s in existing}

        job_postings = self.recruitment.list_published_job_postings()
        results = self.matching_domain_service.filter_job_postings(intern, job_postings)

        has_new_suggestions = False
        for result in results:
            suggestion = getattr(result, "suggestion", result)
            job_posting_id = getattr(
                suggestion,
                "job_posting_id",
                getattr(result, "job_posting_id", None),
            )
            if job_posting_id not in existing_job_posting_ids:
                has_new_suggestions = True
            self.suggestion_repository.save(suggestion)

        if has_new_suggestions and self.event_bus is not None:
            self.event_bus.publish(SuggestionsCalculated(user_id=user_id))

        return results

    def _require_repositories(self):
        if self.suggestion_repository is None:
            raise RuntimeError("MatchingApplicationService requires a suggestion repository")
        if self.profiles is None:
            raise RuntimeError("MatchingApplicationService requires the profiles API")
        if self.recruitment is None:
            raise RuntimeError("MatchingApplicationService requires the recruitment API")
