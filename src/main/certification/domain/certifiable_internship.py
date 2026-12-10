from dataclasses import dataclass


@dataclass(frozen=True)
class CertifiableInternship:
    """What certification needs to know about an internship, in its own terms (bounded context)."""

    id: int
    finished: bool
    approved: bool
    intern_name: str
    job_title: str
