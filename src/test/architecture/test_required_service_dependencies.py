"""BDD tests for issue #281 (D2): required dependencies in application service constructors."""

import inspect

import pytest

from bootstrap.dependencies import DependencyContainer
from certification.application.certification_application_service import (
    CertificationApplicationService,
)
from identity.application.user_application_service import UserApplicationService
from internships.application.internship_application_service import (
    InternshipApplicationService,
)
from matching.application.matching_application_service import (
    MatchingApplicationService,
)
from notifications.application.notification_application_service import (
    NotificationApplicationService,
)
from profiles.application.company_application_service import (
    CompanyApplicationService,
)
from profiles.application.intern_application_service import (
    InternApplicationService,
)
from recruitment.application.job_application_service import JobApplicationService
from recruitment.application.job_posting_application_service import (
    JobPostingApplicationService,
)

APPLICATION_SERVICES = (
    (UserApplicationService, ("user_repository", "authentication_domain_service", "email_sender")),
    (InternApplicationService, ("intern_repository", "identity")),
    (CompanyApplicationService, ("company_repository", "identity")),
    (JobPostingApplicationService, ("job_posting_repository", "profiles")),
    (JobApplicationService, ("job_application_repository", "job_posting_repository", "profiles")),
    (InternshipApplicationService, ("internship_repository", "profiles", "recruitment")),
    (MatchingApplicationService, ("suggestion_repository", "profiles", "recruitment")),
    (CertificationApplicationService, ("certificate_repository", "internships", "recruitment", "profiles")),
    (NotificationApplicationService, ("writer", "reader")),
)

FORBIDDEN_GUARD_METHODS = (
    "_require_repositories",
    "_require_repository",
    "_require_writer",
    "_require_reader",
    "_require_email_sender",
)


@pytest.mark.parametrize("service_cls,_required_params", APPLICATION_SERVICES)
def test_bdd_service_has_no_speculative_require_guard_methods(service_cls, _required_params):
    """
    Dado un servicio de aplicación del monolito modular,
    Cuando se inspeccionan sus métodos declarados,
    Entonces ya no contiene guardas especulativas _require_repositories ni equivalentes.
    """
    # Dado / Cuando
    defined_methods = set(dir(service_cls))

    # Entonces
    for guard_name in FORBIDDEN_GUARD_METHODS:
        assert guard_name not in defined_methods, (
            f"{service_cls.__name__} aún define {guard_name}"
        )


@pytest.mark.parametrize("service_cls,required_params", APPLICATION_SERVICES)
def test_bdd_service_constructor_requires_dependencies_without_none_defaults(
    service_cls, required_params
):
    """
    Dado el constructor de un servicio de aplicación,
    Cuando se inspecciona su firma y se intenta instanciar sin argumentos,
    Entonces los parámetros obligatorios no tienen valor por defecto y falla con TypeError.
    """
    # Dado / Cuando
    signature = inspect.signature(service_cls.__init__)

    # Entonces: ningún parámetro obligatorio acepta default=None
    for param_name in required_params:
        param = signature.parameters[param_name]
        assert param.default is inspect.Parameter.empty, (
            f"{service_cls.__name__}.__init__({param_name}) no debe tener valor por defecto"
        )

    # Y: instanciar sin dependencias falla inmediatamente en construcción
    with pytest.raises(TypeError):
        service_cls()


def test_bdd_dependency_container_resolves_all_services_with_required_dependencies():
    """
    Dado el contenedor de dependencias del composition root,
    Cuando se resuelven los 9 servicios de aplicación,
    Entonces todos se instancian correctamente con sus dependencias obligatorias inyectadas.
    """
    # Dado
    container = DependencyContainer()
    getters = (
        container.get_user_service,
        container.get_intern_service,
        container.get_company_service,
        container.get_job_posting_service,
        container.get_job_application_service,
        container.get_internship_service,
        container.get_matching_service,
        container.get_certification_service,
        container.get_notification_service,
    )

    # Cuando
    services = [getter() for getter in getters]

    # Entonces
    assert len(services) == 9
    assert all(service is not None for service in services)
