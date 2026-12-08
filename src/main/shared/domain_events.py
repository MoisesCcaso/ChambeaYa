from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class CandidateSelected:
    job_application_id: int
    intern_id: int


@dataclass(frozen=True)
class CandidateRejected:
    job_application_id: int
    intern_id: int


@dataclass(frozen=True)
class CandidateReconsidered:
    job_application_id: int
    intern_id: int


@dataclass(frozen=True)
class InternshipEvaluated:
    internship_id: int
    intern_id: int


@dataclass(frozen=True)
class CertificateIssued:
    internship_id: int
    intern_id: int


@dataclass(frozen=True)
class SuggestionsCalculated:
    user_id: int


class InMemoryEventBus:
    """Synchronous in-memory domain event dispatcher for bounded contexts."""

    def __init__(self):
        self._subscribers = {}

    def subscribe(self, event_type, handler):
        self._subscribers.setdefault(event_type, []).append(handler)

    def publish(self, event):
        for handler in self._subscribers.get(type(event), []):
            try:
                handler(event)
            except Exception:
                logger.exception(
                    "Error handling domain event %s", type(event).__name__
                )
