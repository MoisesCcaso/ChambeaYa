# ChambeaYa

Plataforma web para la gestión de prácticas preprofesionales, conectando estudiantes y empresas mediante postulaciones, seguimiento de procesos, recomendaciones basadas en habilidades y certificación digital de prácticas.

**Stack:** Python 3.12+ · Flask 3 · SQLAlchemy · Alembic · SQLite · OpenAPI / Swagger · Poetry · pytest · Postman / Newman · Selenium · JMeter · OWASP ZAP · SonarQube · Docker · Jenkins

## Inicio rápido

```bash
poetry install
cp .env.example .env            # Windows: Copy-Item .env.example .env
poetry run flask --app bootstrap.app:create_app db upgrade
poetry run flask --app bootstrap.app:create_app run --debug --port 5000   # API REST
poetry run flask --app client.app:create_app run --debug --port 5001      # cliente (otra terminal)
```

Abre el cliente en `http://127.0.0.1:5001`; la API REST queda en `http://127.0.0.1:5000`, su documentación interactiva **Swagger UI** en `http://127.0.0.1:5000/docs/` y el contrato OpenAPI en `http://127.0.0.1:5000/openapi.json`. Para una demo con datos precargados, consulta el [modo demo](#92-modo-demo).

---

## Índice

- [1. Equipo de Trabajo](#1-equipo-de-trabajo)
- [2. Propósito del Proyecto](#2-propósito-del-proyecto)
- [3. Funcionalidades](#3-funcionalidades)
  - [3.1 Diagrama de Casos de Uso UML](#31-diagrama-de-casos-de-uso-uml)
  - [3.2 Prototipo (GUI)](#32-prototipo-gui)
  - [3.3 Funcionalidades principales](#33-funcionalidades-principales)
- [4. Modelo de Dominio](#4-modelo-de-dominio)
  - [4.1 Diagrama de Clases](#41-diagrama-de-clases)
  - [4.2 Bounded Contexts](#42-bounded-contexts)
  - [4.3 Entidades](#43-entidades)
  - [4.4 Value Objects](#44-value-objects)
  - [4.5 Servicios de Dominio](#45-servicios-de-dominio)
  - [4.6 Agregados](#46-agregados)
  - [4.7 Fábricas](#47-fábricas)
  - [4.8 Repositorios](#48-repositorios)
  - [4.9 Arquitectura en Capas (dentro de cada contexto)](#49-arquitectura-en-capas-dentro-de-cada-contexto)
- [5. Visión General de Arquitectura](#5-visión-general-de-arquitectura)
  - [5.1 Diagrama de Paquetes](#51-diagrama-de-paquetes)
  - [5.2 Estructura del Proyecto](#52-estructura-del-proyecto)
  - [5.3 Clean Architecture / DDD](#53-clean-architecture--ddd)
  - [5.4 Context Map](#54-context-map)
  - [5.5 Reglas de dependencia verificadas](#55-reglas-de-dependencia-verificadas)
  - [5.6 Rediseño a monolito modular (Práctica 08)](#56-rediseño-a-monolito-modular-práctica-08)
- [6. Prácticas de Desarrollo Aplicadas](#6-prácticas-de-desarrollo-aplicadas)
  - [6.1 Estilos de Programación](#61-estilos-de-programación)
    - [6.1.1 Things](#611-things-cosas--oop)
    - [6.1.2 Error/Exception Handling](#612-errorexception-handling)
    - [6.1.3 Persistent-Tables](#613-persistent-tables-tablas-persistentes)
    - [6.1.4 Trinity](#614-trinity-tres-capas)
    - [6.1.5 Restful](#615-restful)
  - [6.2 Convenciones de Codificación](#62-convenciones-de-codificación)
  - [6.3 Codificación Limpia (Clean Code)](#63-codificación-limpia-clean-code)
  - [6.4 Principios SOLID](#64-principios-solid)
  - [6.5 Domain-Driven Design (DDD)](#65-domain-driven-design-ddd)
    - [6.5.1 Entidades](#651-entidades)
    - [6.5.2 Objetos de Valor](#652-objetos-de-valor)
    - [6.5.3 Servicios de Dominio](#653-servicios-de-dominio)
    - [6.5.4 Agregados y Módulos](#654-agregados-y-módulos)
    - [6.5.5 Fábricas](#655-fábricas)
    - [6.5.6 Repositorios](#656-repositorios)
    - [6.5.7 Arquitectura en Capas](#657-arquitectura-en-capas)
- [7. Gestión del Proyecto](#7-gestión-del-proyecto)
  - [7.1 Tablero Trello](#71-tablero-trello)
  - [7.2 Tablero GitHub Project (Kanban/Scrum)](#72-tablero-github-project-kanbanscrum)
  - [7.3 Distribución de responsabilidades](#73-distribución-de-responsabilidades)
- [8. Tecnologías](#8-tecnologías)
- [9. Ejecución local](#9-ejecución-local)
  - [9.1 Instalación y arranque](#91-instalación-y-arranque)
  - [9.2 Modo demo](#92-modo-demo)
  - [9.3 Ejecución con Docker Compose](#93-ejecución-con-docker-compose)
  - [9.4 Verificación de correo (SMTP)](#94-verificación-de-correo-smtp)
- [10. Interfaz web](#10-interfaz-web)
- [11. API REST](#11-api-rest)
  - [11.1 Documentación OpenAPI 3.0.3 y Swagger UI](#111-documentación-openapi-303-y-swagger-ui)
  - [11.2 Cómo probar la API (Bearer JWT y CSRF)](#112-cómo-probar-la-api-bearer-jwt-y-csrf)
  - [11.3 Formato de errores y códigos de estado](#113-formato-de-errores-y-códigos-de-estado)
  - [11.4 Endpoints por módulo](#114-endpoints-por-módulo)
- [12. Persistencia y migraciones](#12-persistencia-y-migraciones)
- [13. Pruebas](#13-pruebas)
- [14. Integración y despliegue continuo (Jenkins)](#14-integración-y-despliegue-continuo-jenkins)
  - [14.1 Visión general, trigger y variables del Jenkinsfile](#141-visión-general-trigger-y-variables-del-jenkinsfile)
  - [14.2 Construcción Automática (Poetry)](#142-construcción-automática-poetry)
  - [14.3 Pruebas Unitarias, Arquitectura y Cobertura (pytest)](#143-pruebas-unitarias-arquitectura-y-cobertura-pytest)
  - [14.4 Análisis Estático y Quality Gate (SonarQube)](#144-análisis-estático-y-quality-gate-sonarqube)
  - [14.5 Staging Efímero](#145-staging-efímero)
  - [14.6 Pruebas de Performance (JMeter)](#146-pruebas-de-performance-jmeter)
  - [14.7 Pruebas Funcionales (Selenium)](#147-pruebas-funcionales-selenium)
  - [14.8 Pruebas de API (Postman y Newman)](#148-pruebas-de-api-postman-y-newman)
  - [14.9 Pruebas de Seguridad (OWASP ZAP)](#149-pruebas-de-seguridad-owasp-zap)
  - [14.10 Gestión de Entrega y Despliegue (Docker y Docker Hub)](#1410-gestión-de-entrega-y-despliegue-docker-y-docker-hub)
  - [14.11 Gestión de Issues y Trazabilidad](#1411-gestión-de-issues-y-trazabilidad)
  - [14.12 Configuración necesaria en Jenkins](#1412-configuración-necesaria-en-jenkins)

---

# 1. Equipo de Trabajo

| Integrante | Rango asignado | Módulo / Responsabilidad |
|------------|----------------|--------------------------|
| Omar Rivera Olivera | 1–5 | Perfil A (Joven) — UCs 1–5 |
| Edú Sucari Ccansaya | 6–10 | Perfil A (Joven) — UCs 6–10 |
| Moisés Ccaso Idme | 1–5 | Perfil B (Empresa) — UCs 1–5 |
| Jhair Torres Chávez | 1–6 | Sistema — UCs 1–6 |
| Lorenzo Quispe Torrez | 6–7 | Perfil B (Empresa) — UCs 6–7 |
| Roid Huaylla Guzman | 4–8 | Product Backlog — UCs 4–8 |

**URL del repositorio:** `https://github.com/MoisesCcaso/ChambeaYa`

---

# 2. Propósito del Proyecto

ChambeaYa tiene como propósito facilitar la gestión integral de prácticas preprofesionales mediante una plataforma web que conecte estudiantes y empresas. El sistema centraliza la publicación de convocatorias, el proceso de postulación, el seguimiento de las prácticas y la emisión de certificados digitales, optimizando la comunicación entre todos los actores involucrados.

---

# 3. Funcionalidades

## 3.1 Diagrama de Casos de Uso UML

<img width="653" height="350" alt="Diagrama_casos_uso_Usuario1" src="https://github.com/user-attachments/assets/8cc71cd1-e318-4a91-a9f2-13b458c95fff" />
<img width="641" height="402" alt="Diagrama_casos_uso_Interfaz" src="https://github.com/user-attachments/assets/e0c4a67f-6437-4308-b2ad-3c3ba6a44b68" />

## 3.2 Prototipo (GUI)

<img width="2560" height="2274" alt="image" src="https://github.com/user-attachments/assets/34553da9-6040-4355-9546-bb309ab573e5" />

<img width="2560" height="1417" alt="image" src="https://github.com/user-attachments/assets/58c69ccc-fbf3-4980-baee-fed182929df0" />

<img width="2560" height="1504" alt="image" src="https://github.com/user-attachments/assets/8116b851-98e2-4e3a-b504-7fe8d963b0c7" />

<img width="2560" height="1417" alt="image" src="https://github.com/user-attachments/assets/5afbc9f5-3ddd-4e85-910c-a44d63f42d72" />

<img width="2560" height="1417" alt="image" src="https://github.com/user-attachments/assets/10dcebf7-a0a0-4412-83a4-a9753bc3156c" />

<img width="2560" height="1417" alt="image" src="https://github.com/user-attachments/assets/969b9e9f-82d1-4c22-920b-f17beeb7d525" />

## 3.3 Funcionalidades principales

- Gestión de usuarios (registro, activación de cuenta, inicio de sesión, recuperación de contraseña)
- Gestión de perfiles de estudiantes y empresas (datos personales, habilidades, formación, RUC)
- Publicación y administración de convocatorias (CRUD, publicar, cerrar, reabrir, duplicar)
- Postulación a convocatorias (aplicar, cancelar, reconsiderar)
- Matching basado en habilidades (sugerencias con puntaje de compatibilidad)
- Seguimiento de prácticas (iniciar, subir entregables, registrar evaluaciones, finalizar)
- Notificaciones automáticas de eventos (selección, evaluación, certificado, sugerencias)
- Gestión y emisión de certificados digitales (PDF + QR con verificación pública)
- Validación de identidad (DNI/carnet para practicante, RUC para empresa)
- Score de reputación para practicantes
- Vista web con interfaz adaptativa para ambos roles

---

# 4. Modelo de Dominio

## 4.1 Diagrama de Clases

<img width="1754" height="932" alt="ChambeaYa - Domain Model (DDD)" src="https://github.com/user-attachments/assets/6fcab8ba-61e0-482c-aad8-2ad69dfcb3ea" />

> El diagrama usa el lenguaje del negocio (Practicante, Convocatoria, Postulación…). En el código las clases están en inglés: `Intern`, `JobPosting`, `JobApplication`, `Internship`, `Deliverable`, `Evaluation`, `Certificate`… (ver [4.3](#43-entidades)).

## 4.2 Bounded Contexts

El sistema aplica **diseño estratégico (DDD)**: el código se divide por *bounded contexts* (módulos del negocio) y no por capas técnicas. Cada contexto es un paquete propio en `src/main/` con su modelo, sus casos de uso, su persistencia y sus endpoints. El código está en inglés; lo que ve el usuario (interfaz, mensajes, URLs y JSON) sigue en español.

| Bounded context | Paquete | Propósito | Modelo |
|-----------------|---------|-----------|--------|
| Identidad y acceso | `identity` | Registro, activación, inicio de sesión y recuperación de contraseña | `User`, `ExpiringToken` |
| Perfiles | `profiles` | Perfil de practicante y de empresa, identidad, RUC y reputación | `Intern`, `Company`, `FullName`, `RUC` |
| Reclutamiento | `recruitment` | Convocatorias (patrón State) y postulaciones | `JobPosting`, `JobPostingState`, `JobApplication` |
| Matching | `matching` | Compatibilidad entre las habilidades del practicante y los requisitos (patrón Strategy) | `Suggestion`, `MatchingStrategy` |
| Prácticas | `internships` | Ciclo de vida de la práctica, entregables y evaluaciones | `Internship`, `Deliverable`, `Evaluation` |
| Certificación | `certification` | Emisión y verificación de certificados digitales | `Certificate`, `PdfFile`, `QrCode` |
| Notificaciones | `notifications` | Avisos automáticos de eventos del sistema (subdominio genérico) | `Notification` |

Además hay dos paquetes transversales en la API y una aplicación cliente aparte: **`shared`** (*shared kernel*: base de datos, autenticación JWT, errores de negocio, eventos de dominio, mixins y acceso al contenedor), **`bootstrap`** (*composition root*: crea la app Flask de la API, conecta las dependencias, OpenAPI y migraciones) y **`client`** (app Flask independiente que sirve las vistas HTML/CSS/JS).

## 4.3 Entidades

Las entidades tienen identidad propia (id) y encapsulan comportamiento de negocio.

| Entidad | Contexto | Atributos clave | Comportamiento |
|---------|----------|-----------------|----------------|
| `User` | identity | email, password_hash, role, status, activation | register(), login(), activate(), assign_activation_token(), update_password() |
| `Intern` | profiles | first_names, last_names, dni, skills, reputation_score | update_details(), add_skill(), verify_identity(), calculate_score() |
| `Company` | profiles | legal_name, ruc, verified | verify_ruc() |
| `JobPosting` | recruitment | title, description, status, required_skills, benefits | publish(), close(), reopen(), update(), validate_deletion() |
| `JobApplication` | recruitment | status (pendiente/seleccionada/rechazada/cancelada) | select(), reject(), cancel(), reactivate(), reconsider() |
| `Suggestion` | matching | match_score, matched_skills | calculate_compatibility(), is_compatible() |
| `Internship` | internships | status (EN_CURSO/FINALIZADA), deliverables, evaluations | upload_deliverable(), register_evaluation(), finish() |
| `Deliverable` | internships | file_name, uploaded_at | create() (factory estática) |
| `Evaluation` | internships | score (0-100), evaluated_at | is_approved() (umbral ≥ 60) |
| `Notification` | notifications | notification_type, message, metadata, is_read | mark_as_read() |
| `Certificate` | certification | qr_code, document | generate_pdf(), verify_integrity(), verify_qr() |

## 4.4 Value Objects

Son objetos inmutables con validación encapsulada, sin identidad propia.

| Value Object | Contexto | Validación |
|-------------|----------|------------|
| `ExpiringToken` | identity | is_valid() — verifica la expiración contra UTC |
| `FullName` | profiles | validate() — nombres y apellidos obligatorios |
| `RUC` | profiles | is_valid() — algoritmo módulo 11 de SUNAT con prefijos 10, 15, 17, 20 |
| `PdfFile` | certification | verify_integrity() — SHA-256 del contenido |
| `QrCode` | certification | generate() + verify() con hash SHA-256 |

**Fragmento — RUC con validación SUNAT:**

```python
# src/main/profiles/domain/ruc.py
class RUC:
    def __init__(self, number=None):
        self.number = number

    def is_valid(self):
        """
        Validates the RUC number (format + check digit,
        SUNAT modulo 11 algorithm).
        """
        valid_prefixes = ("10", "15", "17", "20")
        factors = (5, 4, 3, 2, 7, 6, 5, 4, 3, 2)
        number = self.number

        if not number or not isinstance(number, str) or not number.isdigit() or len(number) != 11:
            return False

        if number[:2] not in valid_prefixes:
            return False

        digits = [int(d) for d in number[:10]]
        total = sum(d * f for d, f in zip(digits, factors))
        remainder = total % 11
        result = 11 - remainder

        if result == 10:
            check_digit = 0
        elif result == 11:
            check_digit = 1
        else:
            check_digit = result

        return check_digit == int(number[10])
```

## 4.5 Servicios de Dominio

Son clases sin estado que implementan lógica de negocio que no pertenece a una sola entidad.

| Servicio | Contexto | Métodos clave |
|----------|----------|---------------|
| `AuthenticationDomainService` | identity | generate_password_hash(), authenticate(), generate_token(), validate_token() |
| `MatchingDomainService` | matching | calculate_match(), filter_job_postings() |
| `CertificationDomainService` | certification | generate_certificate() |

**Fragmento — MatchingDomainService:**

```python
# src/main/matching/domain/matching_domain_service.py
class MatchingDomainService:
    def calculate_match(self, intern, job_posting):
        if intern is None or job_posting is None:
            return None

        suggestion = Suggestion(
            intern_id=intern.id,
            job_posting_id=job_posting.id,
            job_posting=job_posting,
            matching_strategy=self.matching_strategy,
        )
        suggestion.calculate_compatibility(
            intern.skills,
            job_posting.required_skills,
        )

        return suggestion

    def filter_job_postings(self, intern, job_postings, threshold=50.0):
        """Scores the given job postings; publication is filtered upstream, in SQL."""
        results = []
        for job_posting in job_postings:
            suggestion = self.calculate_match(intern, job_posting)
            if suggestion is not None and suggestion.is_compatible(threshold):
                results.append(suggestion)

        return sorted(results, key=lambda r: r.match_score, reverse=True)
```

> El dominio de `matching` ya no filtra por estado ni importa `JobPosting` de `recruitment` (tarjeta D1): recibe solo convocatorias publicadas, porque `RecruitmentApi.list_published_job_postings()` las filtra en SQL con `IJobPostingRepository.find_published()`. Así el dominio no depende de otro contexto (regla 3 de [§5.5](#55-reglas-de-dependencia-verificadas)).

## 4.6 Agregados

Un agregado es un conjunto de entidades relacionadas donde una raíz garantiza la consistencia de las invariantes.

**Agregado `Internship`** (contexto `internships`; raíz: `Internship`, hijos: `Deliverable`, `Evaluation`):

```
Internship (raíz)
  ├── id, job_application_id, intern_id, company_id, status
  ├── Deliverable[]  — solo se acceden/modifican a través de Internship
  └── Evaluation[]   — solo se acceden/modifican a través de Internship
```

La raíz `Internship` controla todas las operaciones: no se pueden subir entregables si está finalizada, y no se puede finalizar sin entregables ni sin una evaluación aprobada. Los hijos no existen independientemente de la raíz.

`company_id` es una copia intencional del dueño de la convocatoria (tarjeta A7): con ella, `internships` y `certification` validan que la práctica sea de la empresa sin recorrer práctica → postulación → convocatoria en otro contexto.

## 4.7 Fábricas

Son objetos que encapsulan la creación de entidades complejas, asegurando que nazcan en un estado válido.

| Fábrica | Crea | Validaciones |
|---------|------|-------------|
| `JobPostingFactory` | `JobPosting` en estado borrador | company_id obligatorio, título obligatorio, habilidades y beneficios como lista |
| `Internship.start` (factory method) | `Internship` en estado `EN_CURSO` | job_application_id, intern_id y company_id obligatorios |

**Fragmento — JobPostingFactory:**

```python
# src/main/recruitment/domain/job_posting_factory.py
class JobPostingFactory:
    def create_job_posting(self, company_id, title, required_skills=None, description=None, benefits=None):

        if not company_id:
            raise DomainError("La empresa es obligatoria")
        title = JobPosting.normalize_title(title)
        if required_skills is not None:
            JobPosting.validate_list(required_skills, "Las habilidades requeridas")
        if benefits is not None:
            JobPosting.validate_list(benefits, "Los beneficios")

        job_posting = JobPosting()
        job_posting.company_id = company_id
        job_posting.title = str(title).strip()
        job_posting.description = (
            str(description).strip() if description is not None else None
        )
        job_posting.status = JobPosting.STATUS_DRAFT
        for skill in required_skills or []:
            job_posting.add_required_skill(skill)
        for benefit in benefits or []:
            job_posting.add_benefit(benefit)
        return job_posting
```

## 4.8 Repositorios

Cada repositorio tiene una interfaz en la capa `domain` de su contexto (contrato abstracto) y una implementación concreta en la capa `infrastructure` del mismo contexto (SQLAlchemy). Los servicios de aplicación dependen solo de la abstracción.

### Interfaces (capa domain)

| Interfaz | Contexto | Métodos |
|----------|----------|---------|
| `IUserRepository` | identity | save(), find_by_email(), find_by_id(), find_by_activation_token(), find_by_password_reset_token() |
| `IProfileRepository` (`IInternRepository` + `ICompanyRepository`) | profiles | save_intern(), save_company(), find_intern_by_user_id(), find_intern_by_id(), find_company_by_user_id() |
| `IJobPostingRepository` | recruitment | save(), find_by_id(), find_all(), find_published(), search(), find_by_company_id(), delete() |
| `IJobApplicationRepository` | recruitment | save(), save_all(), find_by_id(), find_by_intern_id(), find_by_job_posting_id(), find_by_job_posting_and_intern() |
| `ISuggestionRepository` | matching | save(), find_by_intern_id() |
| `IInternshipRepository` | internships | save(), find_by_id(), find_by_intern_id(), find_by_job_application_id(), find_by_company_id() |
| `INotificationWriter` | notifications | save(), mark_as_read(), mark_all_as_read() |
| `INotificationReader` | notifications | find_by_user_id(), find_unread_by_user_id(), count_unread() |
| `ICertificateRepository` | certification | save(), find_by_id(), find_by_code(), find_by_internship_id() |

Además de los repositorios, el dominio define otros **puertos** (interfaces) para servicios técnicos, con la misma inversión de dependencias:

| Puerto (domain) | Contexto | Métodos | Implementación (infrastructure) |
|-----------------|----------|---------|---------------------------------|
| `IPasswordHasher` | identity | hash(), verify() | `WerkzeugPasswordHasher` |
| `IAuthEmailSender` | identity | send_activation(), send_password_reset(), send_test() | `SmtpAuthEmailSender` |
| `ICertificateRenderer` | certification | render_pdf(), render_qr() | `ReportLabQrCertificateRenderer` (ReportLab + QRCode) |

### Implementaciones (capa infrastructure)

| Implementación | Interfaz(es) | Tecnología |
|----------------|-------------|------------|
| `SqlAlchemyUserRepository` | IUserRepository | SQLAlchemy + SQLite |
| `SqlAlchemyProfileRepository` | IProfileRepository | SQLAlchemy + SQLite |
| `SqlAlchemyJobPostingRepository` | IJobPostingRepository | SQLAlchemy + SQLite |
| `SqlAlchemyJobApplicationRepository` | IJobApplicationRepository | SQLAlchemy + SQLite |
| `SqlAlchemyMatchingRepository` | ISuggestionRepository | SQLAlchemy + SQLite |
| `SqlAlchemyInternshipRepository` | IInternshipRepository | SQLAlchemy + SQLite |
| `SqlAlchemyNotificationRepository` | INotificationWriter + INotificationReader | SQLAlchemy + SQLite |
| `SqlAlchemyCertificateRepository` | ICertificateRepository | SQLAlchemy + SQLite |

Los modelos ORM mapean los atributos en inglés a las columnas existentes (por ejemplo, `status = db.Column("estado", ...)`), así que el esquema de la base de datos no cambió con la traducción.

**Fragmento — Contrato + implementación:**

```python
# src/main/internships/domain/i_internship_repository.py — Interfaz (dominio)
class IInternshipRepository(ABC):
    @abstractmethod
    def save(self, internship):
        pass

    @abstractmethod
    def find_by_id(self, internship_id):
        pass

    @abstractmethod
    def find_by_intern_id(self, intern_id):
        pass

# src/main/internships/infrastructure/sqlalchemy_internship_repository.py — Implementación
class SqlAlchemyInternshipRepository(IInternshipRepository):
    def save(self, internship):
        model = None
        if internship.id is not None:
            model = db.session.get(InternshipModel, internship.id)

        if model is None:
            model = InternshipModel(
                job_application_id=internship.job_application_id,
                intern_id=internship.intern_id,
            )
            db.session.add(model)

        model.status = internship.status
        # self._sync_collection(...) sincroniza Deliverable y Evaluation
        db.session.commit()
        return self._to_internship_domain(model)

    def find_by_id(self, internship_id):
        model = db.session.get(InternshipModel, internship_id)
        return self._to_internship_domain(model)

    def _to_internship_domain(self, model):
        if model is None:
            return None
        deliverables = [Deliverable(id=e.id, internship_id=model.id, file_name=e.file_name, ...) for e in model.deliverables]
        evaluations = [Evaluation(id=ev.id, internship_id=model.id, score=ev.score, ...) for ev in model.evaluations]
        return Internship(id=model.id, ..., deliverables=deliverables, evaluations=evaluations)
```

## 4.9 Arquitectura en Capas (dentro de cada contexto)

La división principal es **por contexto**. Dentro de cada contexto se mantiene Clean Architecture con 4 capas y la regla de dependencia hacia adentro:

```
src/main/<contexto>/
┌──────────────────────────────────────────────────────┐
│  controllers    (Blueprint Flask: HTTP + JSON)        │
│  ┌──────────────────────────────────────────────────┐ │
│  │  application  (servicios de caso de uso, DTOs)   │ │
│  │  ┌──────────────────────────────────────────────┐ │ │
│  │  │  domain  (entidades, value objects,          │ │ │
│  │  │           interfaces de repositorio,         │ │ │
│  │  │           servicios de dominio)              │ │ │
│  │  └──────────────────────────────────────────────┘ │ │
│  └──────────────────────────────────────────────────┘ │
│  infrastructure (repositorios SQLAlchemy, modelos ORM,│
│                  SMTP)                                │
└──────────────────────────────────────────────────────┘
   api.py → API pública interna: fachada (IdentityApi, ProfilesApi, …) que
            devuelve DTOs inmutables (*Ref, UserSummary), nunca entidades;
            lo único que otros contextos pueden usar
```

Son las capas de la arquitectura objetivo: **Controlador** (`controllers`) → **Aplicación** (`application`) → **Dominio** (`domain`) ← **Persistencia** (`infrastructure`).

**Regla de dependencia:** las capas externas dependen de las internas, nunca al revés. `controllers` → `application` → `domain`, e `infrastructure` implementa las interfaces de `domain`. El dominio no importa Flask, SQLAlchemy ni Werkzeug.

---

# 5. Visión General de Arquitectura

**Cliente (Vistas) → API REST → Monolito Modular.** Son dos aplicaciones en dos procesos y puertos distintos. Los dos servidores no se llaman entre sí: el **navegador** descarga las páginas del cliente y luego su JavaScript llama directamente a la API. Lo único que el cliente le pasa al navegador es la dirección de la API (`window.CHAMBEAYA_API_URL`, en `client/templates/base.html`).

<p align="center">
  <img src=".docs/img/arquitectura-general.png" alt="Arquitectura general: el navegador pide las vistas al cliente (:5001) y llama por fetch JSON a la API REST del monolito modular (:5000), que persiste en SQLite" width="900">
</p>

- **Cliente** (`client.app:create_app`): solo sirve HTML, CSS y JS. No importa código del backend ni accede a la base. El JS llama a la API con `fetch(API_URL + ruta, {credentials: "include"})`, envía `Authorization: Bearer <access_token>` (almacenado en `sessionStorage`), obtiene el CSRF desde `GET /auth/csrf-token` y hace en el navegador las redirecciones según la sesión (`/auth/me`).
- **API REST** (`bootstrap.app:create_app`): solo responde JSON (también los errores, incluido el 404). Acepta por CORS únicamente los orígenes exactos de `CLIENT_ORIGINS`, con credenciales.
- **Origen y cookies CSRF:** la API y el cliente corren en el mismo host (`127.0.0.1`) para que la cookie de sesión CSRF (`SameSite=Lax`) viaje entre ambos puertos y coincida con `CLIENT_ORIGINS`. Abre el cliente en **`http://127.0.0.1:5001`** (no `localhost:5001`).

| Variable | Dónde | Valor local |
|----------|-------|-------------|
| `API_URL` | cliente | `http://127.0.0.1:5000` |
| `CLIENT_ORIGINS` | API (CORS) | `http://127.0.0.1:5001` |
| `APP_URL` | API (links de correos y QR del certificado) | `http://127.0.0.1:5001` |

## 5.1 Diagrama de Paquetes

Monolito modular: una sola API Flask y una sola base de datos, divididas en 7 bounded contexts. `bootstrap` (composition root) crea y conecta todo; cada contexto tiene sus 4 capas, sus tablas y su fachada `api.py`; las flechas punteadas son eventos de dominio hacia `notifications`, y todos usan el `shared` kernel.

<p align="center">
  <img src=".docs/img/diagrama-paquetes.png" alt="Diagrama de paquetes: bootstrap conecta los 7 bounded contexts, cada uno con sus capas, tablas y fachada; eventos hacia notifications; shared kernel común" width="1000">
</p>

> **Cómo leer el diagrama (precisiones):**
> - El cliente (`:5001`) no llama a `bootstrap`: no importa nada del backend y solo entrega páginas. Las llamadas HTTP a la API las hace el navegador (ver [§5](#5-visión-general-de-arquitectura)).
> - Las flechas horizontales entre contextos son un resumen. Las dependencias exactas (quién consulta la fachada de quién) están en el [Context Map (§5.4)](#54-context-map): por ejemplo, `certification` consulta a `internships`, `recruitment` y `profiles`, y `matching` no provee nada a `internships`.
> - El `shared` kernel también contiene `domain_events.py` (eventos y bus), `mixins.py` y `web.py` (acceso al contenedor), y las reglas se verifican con todas las pruebas de `src/test/architecture/` (ver [§5.5](#55-reglas-de-dependencia-verificadas)).

## 5.2 Estructura del Proyecto

El código de implementación está en `src/main/` y las pruebas en `src/test/`. Ambos se organizan **por bounded context**: cada contexto tiene sus 4 capas y sus pruebas en una carpeta con el mismo nombre.

```text
ChambeaYa/
├── pyproject.toml / poetry.lock   ← dependencias y build (Poetry)
├── Dockerfile / .dockerignore     ← imagen multi-stage (API + cliente)
├── docker-compose.yml             ← orquestación local / despliegue (api + client)
├── sonar-project.properties       ← configuración de SonarQube
├── Jenkinsfile                    ← pipeline de CI/CD (11 etapas + webhook GitHub)
├── demo.ps1                       ← demo en Windows
├── postman/                       ← colección BDD (`ChambeaYa.postman_collection.json`) y especificación
├── performance/                   ← plan de carga (`ChambeaYa - Pruebas de rendimiento.jmx`)
├── scripts/
│   ├── demo_reset.sh              ← demo en Linux/macOS
│   └── ci/
│       ├── deploy.sh              ← staging efímero en Jenkins (:5002/:5003)
│       ├── deploy_docker.sh       ← despliegue en contenedores Docker (:5000/:5001) + rollback
│       ├── prepare_jmeter_plan.py ← adapta el JMX para ejecución headless
│       ├── check_jmeter_results.py
│       └── check_zap_reports.py
└── src/
    ├── main/
    │   ├── config.py
    │   ├── run.py                 ← entrada `chambeaya` (API REST)
    │   ├── client/                ← cliente (vistas), app aparte
    │   │   ├── app.py · run.py    ← create_app() y entrada `chambeaya-client`
    │   │   ├── views.py           ← rutas que solo renderizan HTML
    │   │   └── templates/ · static/   ← interfaz web y `static/js/contexts/`
    │   ├── bootstrap/             ← composition root de la API
    │   │   ├── app.py             ← create_app()
    │   │   ├── dependencies.py    ← contenedor de dependencias (DIP) y fachadas get_*_api()
    │   │   ├── cors.py            ← CORS para orígenes exactos en CLIENT_ORIGINS
    │   │   ├── error_handlers.py  ← errores → JSON con su código HTTP
    │   │   ├── routes.py · health_routes.py
    │   │   ├── openapi.py         ← contrato OpenAPI 3.0.3 (/openapi.json) y Swagger UI (/docs/)
    │   │   ├── models.py          ← registro de los modelos ORM
    │   │   ├── demo.py · email_cli.py
    │   │   └── migrations/        ← Alembic
    │   ├── shared/                ← shared kernel: database, auth, errors, domain_events, mixins, web
    │   ├── identity/              ← cada contexto:
    │   ├── profiles/              │   ├── api.py (fachada pública, si aplica)
    │   ├── recruitment/           │   ├── messages.py (mensajes HTTP/dominio)
    │   ├── matching/              │   ├── domain/
    │   ├── internships/           │   ├── application/
    │   ├── certification/         │   ├── infrastructure/ (repos + models/)
    │   └── notifications/         │   └── controllers/ (blueprints)
    └── test/
        ├── conftest.py
        ├── identity/ profiles/ recruitment/ matching/
        ├── internships/ certification/ notifications/   ← dominio, aplicación e infraestructura del contexto
        ├── shared/
        ├── bootstrap/             ← app, contenedor, errores, CORS, OpenAPI, Postman y flujos HTTP
        ├── client/                ← vistas, plantillas y assets del cliente
        ├── architecture/          ← reglas de dependencia entre contextos, capas, FKs y DI
        └── functional/            ← Selenium (Page Objects)
```

## 5.3 Clean Architecture / DDD

| Paquete / capa | Responsabilidad | Depende de |
|----------------|-----------------|------------|
| **`<contexto>/domain`** | Entidades, value objects, interfaces de repositorio, servicios de dominio | Solo `shared` (nunca frameworks, capas externas ni otros contextos) |
| **`<contexto>/application`** | Casos de uso, orquestación, event handlers y DTOs | Su `domain`, `shared` y `<otro_contexto>.api` (fachada `*Api` inyectada sin default `None`) |
| **`<contexto>/infrastructure`** | Repositorios SQLAlchemy, modelos ORM, envío de correo, PDF/QR | Su `domain` (implementa sus interfaces) y `shared` |
| **`<contexto>/controllers`** | Blueprints Flask: HTTP, serialización JSON | Su `application`, sus `messages.py`, `shared` (`auth_required`, `shared.web.container`) y `get_*_api()` permitidas |
| **`<contexto>/api.py`** | API pública interna: fachada sobre sus repositorios/servicios y refs inmutables | Su `domain`, su `application`, sus `messages.py` y `shared` |
| **`shared`** | Shared kernel técnico: `db`, `TimestampMixin`, errores HTTP (`errors.py`), `domain_events`, `auth` (JWT) y `web` (contenedor) | Ningún contexto ni `bootstrap` |
| **`bootstrap`** | Composition root de la API: crea la app, conecta repositorios, servicios, event bus y fachadas, registra blueprints, CORS, OpenAPI y errores | Todos los contextos y `shared` |
| **`client`** | Cliente (vistas): renderiza HTML y sirve CSS/JS que consumen la API REST | Solo Flask; nada del backend |

La inyección de dependencias ocurre en **`bootstrap/dependencies.py`**. Ahí se crean los objetos concretos. Cada servicio recibe sus propios repositorios y, para hablar con otro contexto, la **fachada** de ese contexto (`get_profiles_api()`, `get_recruitment_api()`, …). Así un servicio de `recruitment` busca practicantes con `profiles.find_intern_by_user_id(...)` sin conocer el repositorio ni el código de `profiles`.

`create_app` registra el contenedor en `app.extensions["container"]` y los controladores lo usan mediante `shared.web.container`. Así ningún contexto importa `bootstrap`: la dependencia va solo de `bootstrap` hacia los contextos, nunca al revés.

| Fachada (`<contexto>/api.py`) | Métodos que usan los demás contextos | DTO inmutable que devuelve |
|-------------------------------|--------------------------------------|----------------------------|
| `IdentityApi` | `require_active_user(user_id, role)`, `find_user_summary(user_id)` | `UserSummary` (sin credenciales) |
| `ProfilesApi` | `find_intern_by_user_id`, `find_intern_by_id`, `find_company_by_user_id` | `InternRef`, `CompanyRef` |
| `RecruitmentApi` | `find_job_posting`, `find_job_application`, `list_published_job_postings`, `mark_internship_started` | `JobPostingRef`, `JobApplicationRef` |
| `InternshipsApi` | `find_internship`, `get_for_user` | `InternshipRef` |
| `NotificationsApi` | `notify(...)` (Open Host disponible; hoy los contextos notifican por eventos) | — |

## 5.4 Context Map

```mermaid
flowchart LR
    identity["identity<br/>(User)"]
    profiles["profiles<br/>(Intern, Company)"]
    recruitment["recruitment<br/>(JobPosting, JobApplication)"]
    matching["matching<br/>(Suggestion)"]
    internships["internships<br/>(Internship)"]
    certification["certification<br/>(Certificate)"]
    notifications["notifications<br/>(Notification)"]
    shared[["shared kernel<br/>db · errors · eventos · auth JWT"]]

    identity -- "U/D · IdentityApi" --> profiles
    profiles -- "U/D · ProfilesApi" --> recruitment
    profiles -- "U/D · ProfilesApi" --> matching
    profiles -- "U/D · ProfilesApi" --> internships
    profiles -- "U/D · ProfilesApi" --> certification
    profiles -- "U/D · ProfilesApi" --> notifications
    recruitment -- "U/D · RecruitmentApi" --> matching
    recruitment -- "U/D · RecruitmentApi" --> internships
    recruitment -- "U/D · RecruitmentApi" --> certification
    internships -- "U/D · InternshipsApi" --> certification
    recruitment -. "eventos" .-> notifications
    internships -. "eventos" .-> notifications
    certification -. "eventos" .-> notifications
    matching -. "eventos" .-> notifications
```

Las flechas van del contexto que provee (*upstream*) al que consume (*downstream*). El grafo no tiene ciclos (lo verifica la regla 11 de §5.5).

| Relación | Tipo | Cómo se integran |
|----------|------|------------------|
| identity → profiles | Customer/Supplier + Published Language | `profiles` recibe `IdentityApi`: `require_active_user` aplica la regla de rol y estado dentro de identity, y `UserSummary` no expone credenciales |
| profiles → recruitment, matching, internships, certification, notifications | Customer/Supplier + Published Language | Reciben `ProfilesApi` por constructor y obtienen `InternRef`/`CompanyRef` |
| recruitment → matching, internships, certification | Customer/Supplier + Published Language | Reciben `RecruitmentApi` y obtienen `JobPostingRef`/`JobApplicationRef`. `internships` avisa con `mark_internship_started` cuando inicia una práctica, así `recruitment` no depende de `internships` |
| internships → certification | Customer/Supplier + Anticorruption Layer | `certification` traduce `InternshipRef` a su propio modelo `CertifiableInternship` |
| recruitment, internships, certification, matching → notifications | Eventos de dominio (Publish/Subscribe) | Publican `CandidateSelected`, `CandidateRejected`, `CandidateReconsidered`, `InternshipEvaluated`, `CertificateIssued`, `SuggestionsCalculated` en el `InMemoryEventBus`; `NotificationEventHandler` se suscribe y resuelve el destinatario con `ProfilesApi` |
| todos → shared | Shared Kernel | `db`, `TimestampMixin`, errores (`DomainError`, `NotFoundError`, …), eventos de dominio, `auth` (JWT) y `web` (contenedor) |

### Propiedad de los datos

Todos los contextos comparten una sola base de datos y una sola cadena de migraciones (`bootstrap/migrations/`), pero **cada tabla tiene un único contexto dueño**: el paquete donde vive su modelo ORM (`<contexto>/infrastructure/models/`). Solo el dueño lee y escribe su tabla. Los demás contextos piden esos datos a su fachada `api.py`, nunca con un JOIN ni importando el modelo.

| Contexto dueño | Tabla | Referencias a otros contextos (solo ID, sin FK) | FK internas |
|----------------|-------|-------------------------------------------------|-------------|
| identity | `usuarios` | — | — |
| profiles | `practicantes` | `usuario_id` → identity | — |
| profiles | `empresas` | `usuario_id` → identity | — |
| recruitment | `convocatorias` | `empresa_id` → profiles | — |
| recruitment | `postulaciones` | `practicante_id` → profiles | `convocatoria_id` → `convocatorias` |
| matching | `sugerencias` | `practicante_id` → profiles, `convocatoria_id` → recruitment | — |
| internships | `practicas` | `postulacion_id` → recruitment, `practicante_id` → profiles, `empresa_id` → profiles (copia del dueño de la convocatoria) | — |
| internships | `entregables` | — | `practica_id` → `practicas` |
| internships | `evaluaciones` | — | `practica_id` → `practicas` |
| certification | `certificados` | `practica_id` → internships | — |
| notifications | `notificaciones` | `usuario_destino_id` → identity | — |

- **Entre contextos** solo se guarda el ID, sin restricción de clave foránea ni `relationship()` del ORM. La integridad la valida la capa de aplicación por medio de la fachada del otro contexto (por ejemplo, `internships` pregunta a `RecruitmentApi` por la postulación antes de iniciar una práctica).
- **Dentro de un contexto** las FK se mantienen, porque protegen su propio agregado (`postulaciones → convocatorias`, `entregables`/`evaluaciones → practicas`).
- **Datos copiados a propósito**: `practicas.empresa_id` repite el dueño de la convocatoria para validar permisos sin recorrer otro contexto.
- **Separación física**: como ninguna tabla depende de otra fuera de su contexto, cada contexto puede pasar a su propia base de datos (o microservicio) moviendo sus tablas y su parte de las migraciones, sin tocar a los demás. SQLite no tiene esquemas, así que hoy la separación es lógica.

## 5.5 Reglas de dependencia verificadas

`src/test/architecture/test_bounded_contexts.py` analiza cada módulo con `ast` y hace fallar la suite si:

1. un contexto importa otro contexto sin pasar por su `api.py`;
2. un contexto importa `bootstrap` (ni siquiera sus controladores: usan `shared.web.container` y `shared.auth`);
3. una capa `domain` depende de `application`, `infrastructure`, `controllers`, de un framework o de **otro contexto** (ni siquiera de su `api.py`: cada dominio usa su propio modelo, como `CertifiableInternship`);
4. `shared` depende de un contexto o de `bootstrap`;
5. a un contexto le falta alguna de sus 4 capas, reaparece `presentation/` (ahora `controllers/`) o los paquetes por capa técnica (`application/`, `domain/`, `infrastructure/`, `frameworks/`);
6. un controlador usa un getter del contenedor de otro contexto en vez de su fachada `get_*_api()`. El dueño de cada getter se deduce de las clases que construye en `dependencies.py`;
7. un servicio armado por el contenedor recibe un repositorio o servicio de otro contexto en vez de una fachada `*Api`;
8. `client` importa el backend o el backend importa `client`;
9. `bootstrap/` vuelve a tener `templates/` o `static/`.
10. un controlador llama a `get_profiles_api()`/`get_notifications_api()` (orquestación fuera del caso de uso), a un `get_*_repository()` o hay un `except Exception: pass`;
11. los contextos forman un **ciclo** de dependencias (se arma el grafo con los imports y con las fachadas que el contenedor inyecta a cada servicio);
12. una tabla no tiene un único contexto dueño, una **FK** apunta a una tabla de otro contexto o un **`relationship()`** navega hacia un modelo de otro contexto. El dueño se deduce del paquete del modelo (ver *Propiedad de los datos* en §5.4), así que la regla también cubre tablas nuevas.

Además, otros tres archivos de `src/test/architecture/` (en estilo Dado / Cuando / Entonces) comprueban el comportamiento real en la base de datos y en los constructores:

13. `test_no_cross_context_foreign_keys.py` (A5) y `test_no_cross_context_relationships.py` (A6): borrar un usuario no borra en cascada su perfil (ni una empresa sus convocatorias), las FK internas de un contexto siguen activas en SQLite, y la migración de Alembic sube y baja sin perder datos;
14. `test_required_service_dependencies.py` (D2): cada servicio de aplicación exige sus dependencias en el constructor (sin `None` por defecto ni guardas `_require_*`), y el contenedor puede construirlos todos.

Todas estas pruebas corren en la etapa 2 del pipeline (pytest): si alguien reintroduce un acoplamiento, el build falla y no se despliega.

## 5.6 Rediseño a monolito modular (Práctica 08)

**Punto de partida.** El código ya estaba organizado por bounded context, pero los contextos seguían acoplados por dentro: había FK y `relationship()` del ORM entre tablas de distintos contextos, dependencias cíclicas (`recruitment` ↔ `internships` y contextos ↔ `bootstrap`), fachadas `api.py` que devolvían entidades de dominio, dominios que usaban modelos de otros contextos y lógica de aplicación en los controladores.

**Objetivo.** Que cada contexto sea un módulo realmente independiente, de modo que se pueda extraer como microservicio sin tocar a los demás: datos propios, comunicación solo por fachadas (DTOs) o eventos, y reglas verificadas automáticamente.

El trabajo se dividió en 25 tarjetas (issues #266–#290 en GitHub Project), agrupadas así:

**1. Separación de datos**

| Tarjeta | Issue | Problema | Solución |
|---|---|---|---|
| **A5** | [#267](https://github.com/MoisesCcaso/ChambeaYa/issues/267) | 10 FK entre tablas de distintos contextos | Se eliminaron; entre contextos solo se guarda el ID (migración Alembic sin pérdida de datos) |
| **A6** | [#266](https://github.com/MoisesCcaso/ChambeaYa/issues/266) | `relationship()` del ORM entre contextos (borrar un usuario borraba su perfil en cascada) | Se eliminaron; cada modelo solo navega dentro de su contexto |
| **A7** | [#279](https://github.com/MoisesCcaso/ChambeaYa/issues/279) | Para saber de qué empresa era una práctica se recorría práctica → postulación → convocatoria | `Internship` guarda una copia de `company_id` |
| **A17** | [#268](https://github.com/MoisesCcaso/ChambeaYa/issues/268) | No estaba documentado qué contexto es dueño de cada tabla | Tabla de propiedad de datos en [§5.4](#54-context-map) |

**2. Comunicación entre contextos**

| Tarjeta | Issue | Problema | Solución |
|---|---|---|---|
| **A1** | [#278](https://github.com/MoisesCcaso/ChambeaYa/issues/278) | Dependencia cíclica entre `recruitment` e `internships` | `internships` avisa con `RecruitmentApi.mark_internship_started`; `recruitment` ya no depende de `internships` |
| **A3** | [#272](https://github.com/MoisesCcaso/ChambeaYa/issues/272) | Las fachadas `api.py` devolvían entidades de dominio | Devuelven DTOs inmutables (`InternRef`, `JobPostingRef`, `InternshipRef`…) |
| **A4** | [#274](https://github.com/MoisesCcaso/ChambeaYa/issues/274) | `IdentityApi` exponía el `User` completo (hash de contraseña y tokens) | Devuelve `UserSummary` y aplica la regla con `require_active_user` |
| **A13** | [#273](https://github.com/MoisesCcaso/ChambeaYa/issues/273) | `internships` conocía la máquina de estados de `JobApplication` | `JobApplicationRef.is_selected` responde la pregunta de negocio; los estados quedan dentro de `recruitment` |
| **A2** | [#276](https://github.com/MoisesCcaso/ChambeaYa/issues/276) | El dominio de `certification` usaba DTOs de otros tres contextos | Modelo propio `CertifiableInternship`; la capa de aplicación traduce (capa anticorrupción) |
| **A10** | [#284](https://github.com/MoisesCcaso/ChambeaYa/issues/284) | Los servicios llamaban a `notifications` de forma síncrona | Eventos de dominio (`CandidateSelected`, `CertificateIssued`…) en un bus; `notifications` se suscribe |

**3. Capas y composición**

| Tarjeta | Issue | Problema | Solución |
|---|---|---|---|
| **A8** | [#287](https://github.com/MoisesCcaso/ChambeaYa/issues/287) | Autenticación por sesión repetida en cada controlador | JWT con un decorador único `@auth_required` (`shared/auth.py`) |
| **A9** | [#286](https://github.com/MoisesCcaso/ChambeaYa/issues/286) | Ciclo contextos ↔ `bootstrap` (Service Locator global) | El contenedor se registra en la app y los controladores lo usan vía `shared.web.container` |
| **A11** | [#283](https://github.com/MoisesCcaso/ChambeaYa/issues/283) | El controlador de certificados usaba el repositorio y generaba el PDF/QR | Lo hace el servicio de aplicación con el puerto `ICertificateRenderer` |
| **A12** | [#282](https://github.com/MoisesCcaso/ChambeaYa/issues/282) | Lógica de aplicación en los controladores (notificaciones, resolución de empresa) | Movida a los servicios de aplicación |
| **D2** | [#281](https://github.com/MoisesCcaso/ChambeaYa/issues/281) | Dependencias opcionales y guardas `_require_repositories` | Dependencias obligatorias en el constructor |
| **D6** | [#271](https://github.com/MoisesCcaso/ChambeaYa/issues/271) | `seed_demo_data` escribía directamente en el ORM de 7 contextos | Usa los servicios de aplicación |

**4. Duplicación y limpieza**

| Tarjeta | Issue | Problema | Solución |
|---|---|---|---|
| **D1** | [#280](https://github.com/MoisesCcaso/ChambeaYa/issues/280) | `matching` filtraba convocatorias publicadas en memoria; sugerencias que nunca se leían | Filtro en SQL (`find_published`) y sugerencias resueltas |
| **D3** | [#275](https://github.com/MoisesCcaso/ChambeaYa/issues/275) | Validación de rol/estado duplicada en los servicios de `profiles` | Se usa `IdentityApi.require_active_user` |
| **D4** | [#277](https://github.com/MoisesCcaso/ChambeaYa/issues/277) | El shared kernel tenía mensajes propios de cada contexto | Cada contexto tiene su `messages.py`; `shared` queda solo con lo técnico |
| **D5** | [#270](https://github.com/MoisesCcaso/ChambeaYa/issues/270) | Serializadores `_dump_list`/`_load_list` copiados en 3 repositorios | Tipo de columna común `JsonList` (`shared/database.py`) |
| **B1** | [#285](https://github.com/MoisesCcaso/ChambeaYa/issues/285) | `/matching/calcular` creaba una notificación nueva en cada llamada | Solo se notifica si hay sugerencias nuevas |

**5. Contrato, frontend y verificación**

| Tarjeta | Issue | Problema | Solución |
|---|---|---|---|
| **A14** | [#288](https://github.com/MoisesCcaso/ChambeaYa/issues/288) | Contrato OpenAPI incompleto | OpenAPI 3.0.3 con schemas, tags por módulo y `bearerAuth`; Swagger UI en `/docs/` |
| **A15** | [#289](https://github.com/MoisesCcaso/ChambeaYa/issues/289) | `app.js` del cliente con todo el frontend | JS dividido por bounded context (`static/js/contexts/`) |
| **A16** | [#269](https://github.com/MoisesCcaso/ChambeaYa/issues/269) | Las pruebas de arquitectura no cubrían dominio aislado, FK ni ciclos | Reglas 3, 11 y 12 de [§5.5](#55-reglas-de-dependencia-verificadas) |
| **V1** | [#290](https://github.com/MoisesCcaso/ChambeaYa/issues/290) | — | Verificación final (pytest, SonarQube, Selenium, Postman) y merge a `main` |

**Resultado.** Ningún contexto importa el código interno de otro ni a `bootstrap`; no hay FK, `relationship()` ni ciclos entre contextos; y cada regla está protegida por una prueba de [§5.5](#55-reglas-de-dependencia-verificadas) que corre en Jenkins antes de desplegar.

---

# 6. Prácticas de Desarrollo Aplicadas

## 6.1 Estilos de Programación

### 6.1.1 Things (Cosas / OOP)

Las entidades de dominio encapsulan estado y comportamiento juntos. No son DTOs anémicos — contienen las reglas de negocio que protegen sus invariantes. `Internship` gestiona su ciclo de vida (`EN_CURSO` → `FINALIZADA`) y solo permite transiciones válidas.

```python
# src/main/internships/domain/internship.py
class Internship:
    STATUS_IN_PROGRESS = "EN_CURSO"
    STATUS_FINISHED = "FINALIZADA"

    def __init__(self, id=None, job_application_id=None, intern_id=None,
                 status=None, deliverables=None, evaluations=None):
        self.id = id
        self.job_application_id = job_application_id
        self.intern_id = intern_id
        self.status = status or self.STATUS_IN_PROGRESS
        self.deliverables = deliverables or []
        self.evaluations = evaluations or []

    def upload_deliverable(self, file_name):
        if self.status == self.STATUS_FINISHED:
            raise ConflictError("No se pueden subir entregables a una práctica finalizada")

        deliverable = Deliverable.create(internship_id=self.id, file_name=file_name)
        self.deliverables.append(deliverable)
        return deliverable

    def finish(self):
        if self.status != self.STATUS_IN_PROGRESS:
            raise ConflictError("La práctica ya está finalizada")
        if not self.deliverables:
            raise ConflictError("No se puede finalizar una práctica sin entregables registrados")
        if not any(evaluation.is_approved() for evaluation in self.evaluations):
            raise ConflictError(
                "No se puede finalizar una práctica sin una evaluación aprobada"
            )

        self.status = self.STATUS_FINISHED
        return self
```

### 6.1.2 Error/Exception Handling

El dominio y la capa de aplicación lanzan **excepciones de negocio tipadas** (`src/main/shared/errors.py`); cada una lleva su código HTTP. Un único punto, `src/main/bootstrap/error_handlers.py`, las convierte en `{"error": "<mensaje>"}`. Así las rutas no repiten `try/except` y toda la API responde los errores con el mismo formato (ver [11. API REST](#11-api-rest)).

| Excepción | HTTP | Uso |
|---|---|---|
| `DomainError` | 400 | Datos inválidos o regla de validación |
| `AuthenticationError` | 401 | Credenciales inválidas |
| `ForbiddenError` | 403 | Recurso ajeno o rol que no corresponde |
| `NotFoundError` | 404 | El recurso no existe |
| `ConflictError` | 409 | El estado actual impide la acción, o el recurso está duplicado |

Todas heredan de `ValueError`, así que el código que ya captura `ValueError` sigue funcionando. Los errores de infraestructura también tienen su respuesta: `EmailDeliveryError` → 503, `IntegrityError` → 409 y, para cualquier otro error inesperado, un 500 genérico que no expone detalles internos y queda registrado en el log.

```python
# src/main/shared/errors.py
class DomainError(ValueError):
    """Invalid input or broken business rule (400 Bad Request)."""

    status_code = 400

class ConflictError(DomainError):
    """The resource's current state does not allow the operation (409 Conflict)."""

    status_code = 409

# src/main/recruitment/domain/job_posting_state.py — guard clause en el dominio
class JobPostingState(ABC):
    """State of a JobPosting (State pattern).

    Each transition returns the next state; forbidden ones raise ConflictError (409).
    The closing date belongs to the closed state only.
    """
    name = None
    closing_date = None

    def publish(self):
        raise ConflictError("Solo una convocatoria en borrador puede publicarse")

# src/main/bootstrap/error_handlers.py — traducción centralizada a HTTP
@app.errorhandler(DomainError)
def handle_domain_error(error):
    return _error(str(error), error.status_code)  # _error → jsonify({"error": ...}), código
```

### 6.1.3 Persistent-Tables (Tablas Persistentes)

Cada modelo ORM hereda de `db.Model` y mapea directamente a una tabla SQL. Las columnas usan tipos explícitos, índices en referencias entre contextos, unicidad y defaults. Los campos no escalares (listas) se serializan como JSON text mediante `JsonList`.

```python
# src/main/profiles/infrastructure/models/intern_model.py
class InternModel(TimestampMixin, db.Model):
    __tablename__ = "practicantes"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column("usuario_id", db.Integer, unique=True, nullable=False, index=True)
    first_names = db.Column("nombres", db.String(120), nullable=True)
    last_names = db.Column("apellidos", db.String(120), nullable=True)
    dni = db.Column(db.String(20), unique=True, nullable=True)
    university_id_card = db.Column("carnet_universitario", db.String(40), unique=True, nullable=True)
    skills = db.Column("habilidades", JsonList(), nullable=True)
    education = db.Column("formacion_educativa", JsonList(), nullable=True)
    reputation_score = db.Column("score_reputacion", db.Float, nullable=False, default=0.0)
    identity_verified = db.Column("identidad_verificada", db.Boolean, nullable=False, default=False)
```

### 6.1.4 Trinity (Tres Capas)

Cada petición cruza tres capas estrictas. **Route** (framework) construye dependencias, recibe HTTP y serializa la respuesta JSON. **Application Service** orquesta usando servicios de dominio e interfaces de repositorio. **Domain Service** aplica las reglas de negocio. Cada capa solo conoce a la inmediata inferior.

```python
# src/main/matching/controllers/matching_routes.py — Route
@matching_bp.get("/sugerencias")
@auth_required
def suggest_job_postings():
    """GET /matching/sugerencias — Suggested job postings for the intern."""
    user_id = g.usuario_id

    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401

    results = build_matching_service().suggest_job_postings(user_id)

    return jsonify([serialize_result(r) for r in results]), 200

def build_matching_service():
    return container.get_matching_service()

# src/main/matching/application/matching_application_service.py — Application Service
class MatchingApplicationService:
    def suggest_job_postings(self, user_id, threshold=50.0):
        intern = self.profiles.find_intern_by_user_id(user_id)  # ProfilesApi
        if intern is None:
            raise ForbiddenError("Practicante no encontrado")

        job_postings = self.recruitment.list_published_job_postings()  # RecruitmentApi
        return self.matching_domain_service.filter_job_postings(intern, job_postings, threshold)

# src/main/matching/domain/matching_domain_service.py — Domain Service
class MatchingDomainService:
    def filter_job_postings(self, intern, job_postings, threshold=50.0):
        """Scores the given job postings; publication is filtered upstream, in SQL."""
        results = []
        for job_posting in job_postings:
            suggestion = self.calculate_match(intern, job_posting)
            if suggestion is not None and suggestion.is_compatible(threshold):
                results.append(suggestion)

        return sorted(results, key=lambda r: r.match_score, reverse=True)
```

### 6.1.5 Restful

La API usa URLs semánticas con sustantivos en plural, verbos HTTP según su propósito (POST=crear 201, GET=consultar 200, PUT=actualizar 200, DELETE=eliminar 200) y un código de estado para cada resultado: 400 validación, 401 sin sesión, 403 sin permiso, 404 no encontrado y 409 conflicto. Las acciones que cambian el estado de un recurso (`/publicar`, `/cerrar`, `/seleccionar`, …) se modelan como subrecursos con `POST`.

```python
# src/main/internships/controllers/internship_routes.py
@internship_bp.post("")
@auth_required
def start_internship():
    user_id = get_authenticated_user_id()
    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401

    job_application_id = (request.get_json(silent=True) or {}).get("postulacion_id")
    internship = build_internship_service().start_internship(user_id, job_application_id)
    return jsonify(serialize_internship(internship)), 201

@internship_bp.get("/<int:internship_id>")
@auth_required
def get_internship(internship_id):
    user_id = get_authenticated_user_id()
    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401
    internship = build_internship_service().get_for_user(user_id, internship_id)
    return jsonify(serialize_internship(internship)), 200

@internship_bp.post("/<int:internship_id>/evaluar")
@auth_required
def register_evaluation(internship_id):
    user_id = get_authenticated_user_id()
    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401

    payload = request.get_json(silent=True) or {}
    internship = build_internship_service().evaluate(user_id, internship_id, payload.get("puntaje"))
    data = serialize_internship(internship)
    return jsonify(data), 201

@internship_bp.post("/<int:internship_id>/finalizar")
@auth_required
def finish_internship(internship_id):
    user_id = get_authenticated_user_id()
    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401

    data = serialize_internship(build_internship_service().finish(user_id, internship_id))
    return jsonify(data), 200
```

## 6.2 Convenciones de Codificación

### snake_case para funciones, métodos y variables

```python
# src/main/profiles/domain/intern.py
def add_skill(self, skill):
    normalized_skill = self._normalize_text(skill)
    if normalized_skill and normalized_skill not in self.skills:
        self.skills.append(normalized_skill)
    self.calculate_score()

    return self
```

### PascalCase para clases

```python
# src/main/internships/domain/internship.py
class Internship: ...

# src/main/internships/domain/evaluation.py
class Evaluation: ...
```

### UPPER_CASE para constantes de dominio

```python
# src/main/internships/domain/evaluation.py
PASSING_SCORE = 60.0

# src/main/notifications/domain/notification.py
class Notification:
    # Values are persisted and read by the frontend: they stay in Spanish.
    TYPE_JOB_APPLICATION_SELECTED = "POSTULACION_SELECCIONADA"
    TYPE_EVALUATION_AVAILABLE = "EVALUACION_DISPONIBLE"
    TYPE_CERTIFICATE_ISSUED = "CERTIFICADO_EMITIDO"
    TYPE_NEW_SUGGESTIONS = "NUEVAS_SUGERENCIAS"

    def __init__(self, id=None, recipient_user_id=None, notification_type=None, message=None,
                 metadata=None, is_read=False, created_at=None):
        self.id = id
        self.recipient_user_id = recipient_user_id
        self.notification_type = notification_type
        self.message = message
        self.metadata = metadata or {}
        self.is_read = is_read
        self.created_at = created_at

    def mark_as_read(self):
        self.is_read = True
```

### Prefijo `_` para métodos privados

```python
# src/main/recruitment/infrastructure/sqlalchemy_job_posting_repository.py
def _to_job_posting_domain(self, model): ...

# src/main/recruitment/infrastructure/sqlalchemy_job_application_repository.py
def _upsert(self, job_application): ...

def _to_job_application_domain(self, model): ...
```

### Imports ordenados por capa arquitectónica

```python
# src/main/certification/controllers/certificate_routes.py
from urllib.parse import quote                            # stdlib

from flask import Blueprint, current_app, jsonify, send_file, g  # terceros

from shared.auth import auth_required                     # shared kernel
from shared.web import container                          # contenedor registrado por el composition root
from certification.messages import CERTIFICATE_NOT_FOUND, NOT_AUTHENTICATED  # mensajes del contexto
```

## 6.3 Codificación Limpia (Clean Code)

- [6.3.1 Nombres descriptivos](#631-nombres-descriptivos)
- [6.3.2 Funciones pequeñas](#632-funciones-pequeñas-una-responsabilidad)
- [6.3.3 Docstrings en endpoints](#633-docstrings-en-endpoints)
- [6.3.4 Imports por capa](#634-imports-por-capa-arquitectónica)
- [6.3.5 Objetos con comportamiento](#635-objetos-con-comportamiento-no-anémicos)
- [6.3.6 Guard clauses + excepciones](#636-guard-clauses--excepciones)
- [6.3.7 Interfaces segregadas](#637-interfaces-segregadas)

### 6.3.1 Nombres descriptivos

Los nombres comunican intención sin requerir comentarios adicionales. El método `calculate_compatibility` describe exactamente qué hace: recibe dos listas de habilidades y calcula un score.

```python
# src/main/matching/domain/suggestion.py
def calculate_compatibility(self, intern_skills, required_skills):
    self.match_score, self.matched_skills = (
        self.matching_strategy.calculate_compatibility(
            intern_skills, required_skills
        )
    )
    return self.match_score
```

### 6.3.2 Funciones pequeñas (una responsabilidad)

Cada función hace una sola cosa. `issue_certificado()` de la ruta solo atiende HTTP y delega; `serialize_certificado()` solo transforma a dict.

```python
# src/main/certification/controllers/certificate_routes.py
@certificate_bp.post("/<int:internship_id>/emitir")
@auth_required
def issue_certificate_route(internship_id):
    user_id = get_authenticated_user_id()
    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401

    certificate, created = build_certification_service().issue_certificate(
        user_id, internship_id
    )

    return jsonify(serialize_certificate(certificate)), 201 if created else 200

def serialize_certificate(certificate):
    return {
        "id": certificate.id,
        "practica_id": certificate.internship_id,
        "codigo_qr": {
            "valor": certificate.qr_code.value,
            "url_verificacion": (
                certificate.qr_code.verification_url
                or f"/certificados/verificar/{certificate.qr_code.value}"
            ),
            "imagen_url": f"/certificados/{certificate.qr_code.value}/qr",
        } if certificate.qr_code else None,
        "documento": {
            "url": (
                certificate.document.url
                or f"/certificados/practica/{certificate.internship_id}/pdf"
            ),
        } if certificate.document else None,
    }
```

### 6.3.3 Docstrings en endpoints

Los endpoints REST llevan docstring describiendo el método HTTP y la operación que realizan.

```python
# src/main/matching/controllers/matching_routes.py
@matching_bp.get("/sugerencias")
def suggest_job_postings():
    """GET /matching/sugerencias — Suggested job postings for the intern."""
    ...

@matching_bp.post("/calcular")
def calculate_match():
    """POST /matching/calcular — Calculate and store the intern's matches."""
    ...
```

### 6.3.4 Imports por capa arquitectónica

Los imports se organizan según la dependencia entre capas: framework → domain → application → infrastructure.

```python
# src/main/recruitment/controllers/job_application_routes.py
from flask import Blueprint, jsonify, g                        # framework

from shared.auth import auth_required                          # shared kernel
from shared.web import container                               # contenedor registrado por el composition root
from recruitment.messages import NOT_AUTHENTICATED             # mensajes del contexto
```

### 6.3.5 Objetos con comportamiento (no anémicos)

Las entidades no son simples contenedores de datos; encapsulan validación y lógica de negocio.

```python
# src/main/certification/domain/pdf_file.py
class PdfFile:
    @staticmethod
    def create(internship_id, content, url=None):
        if not content:
            raise DomainError("Debe proveerse el contenido del PDF para generar el archivo")

        content_bytes = content.encode() if isinstance(content, str) else content
        integrity_hash = hashlib.sha256(content_bytes).hexdigest()
        return PdfFile(
            url=url,
            integrity_hash=integrity_hash,
            content=content_bytes.decode("utf-8"),
        )

    def verify_integrity(self, content):
        if content is None or not self.integrity_hash:
            return False
        content_bytes = content.encode() if isinstance(content, str) else content
        return hashlib.sha256(content_bytes).hexdigest() == self.integrity_hash
```

### 6.3.6 Guard clauses + excepciones

Validar primero, ejecutar después. Las precondiciones se verifican al inicio del método con guard clauses cortas.

```python
# src/main/internships/domain/internship.py
def finish(self):
    if self.status != self.STATUS_IN_PROGRESS:
        raise ConflictError("La práctica ya está finalizada")
    if not self.deliverables:
        raise ConflictError("No se puede finalizar una práctica sin entregables registrados")
    if not any(evaluation.is_approved() for evaluation in self.evaluations):
        raise ConflictError(
            "No se puede finalizar una práctica sin una evaluación aprobada"
        )

    self.status = self.STATUS_FINISHED
    return self

# src/main/recruitment/domain/job_application.py
def cancel(self):
    if self.status != self.STATUS_PENDING:
        raise ConflictError("Solo una postulación pendiente puede retirarse")
    self.status = self.STATUS_CANCELLED
    return self
```

### 6.3.7 Interfaces segregadas

Interfaces pequeñas y específicas; cada cliente depende solo de los métodos que realmente usa.

```python
# src/main/notifications/domain/i_notification_writer.py
class INotificationWriter(ABC):
    @abstractmethod
    def save(self, notification):
        pass

    @abstractmethod
    def mark_as_read(self, user_id, notification_id):
        pass

    @abstractmethod
    def mark_all_as_read(self, user_id):
        pass

# src/main/notifications/domain/i_notification_reader.py
class INotificationReader(ABC):
    @abstractmethod
    def find_by_user_id(self, user_id):
        pass

    @abstractmethod
    def find_unread_by_user_id(self, user_id):
        pass

    @abstractmethod
    def count_unread(self, user_id):
        pass
```

## 6.4 Principios SOLID

- [6.4.1 SRP — Single Responsibility Principle](#641-srp--single-responsibility-principle)
- [6.4.2 OCP — Open/Closed Principle](#642-ocp--openclosed-principle)
- [6.4.3 LSP — Liskov Substitution Principle](#643-lsp--liskov-substitution-principle)
- [6.4.4 ISP — Interface Segregation Principle](#644-isp--interface-segregation-principle)
- [6.4.5 DIP — Dependency Inversion Principle](#645-dip--dependency-inversion-principle)

### 6.4.1 SRP — Single Responsibility Principle

Cada clase tiene una única razón de cambiar. `Notification` solo conoce su estado de dominio; las rutas de `notification_routes.py` solo atienden HTTP y serializan; `SqlAlchemyNotificationRepository` solo persiste.

```python
# src/main/notifications/domain/notification.py — Solo dominio
class Notification:
    TYPE_JOB_APPLICATION_SELECTED = "POSTULACION_SELECCIONADA"
    TYPE_EVALUATION_AVAILABLE = "EVALUACION_DISPONIBLE"
    TYPE_CERTIFICATE_ISSUED = "CERTIFICADO_EMITIDO"
    TYPE_NEW_SUGGESTIONS = "NUEVAS_SUGERENCIAS"

    def __init__(self, id=None, recipient_user_id=None, notification_type=None, message=None,
                 metadata=None, is_read=False, created_at=None):
        self.id = id
        self.recipient_user_id = recipient_user_id
        self.notification_type = notification_type
        self.message = message
        self.metadata = metadata or {}
        self.is_read = is_read
        self.created_at = created_at

    def mark_as_read(self):
        self.is_read = True

# src/main/notifications/controllers/notification_routes.py — Solo HTTP
@notification_bp.get("")
def list_notifications():
    user_id = get_authenticated_user_id()
    if user_id is None:
        return jsonify({"error": NOT_AUTHENTICATED}), 401

    notifications = build_notification_service().list_notifications(user_id)

    return jsonify([serialize_notification(n) for n in notifications]), 200

def serialize_notification(notification):
    return {
        "id": notification.id,
        "usuario_destino_id": notification.recipient_user_id,
        "tipo": notification.notification_type,
        "mensaje": notification.message,
        "metadata": notification.metadata,
        "leida": notification.is_read,
        "created_at": notification.created_at.isoformat() if notification.created_at else None,
    }
```

### 6.4.2 OCP — Open/Closed Principle

Para agregar un nuevo tipo de notificación solo se crea una constante en `Notification` y se suscribe un handler al evento de dominio correspondiente en `NotificationEventHandler`. No se modifica el ApplicationService, las rutas ni el repositorio del contexto `notifications`, y los demás contextos permanecen desacoplados publicando eventos en `InMemoryEventBus`.

```python
# src/main/notifications/domain/notification.py — Abierto a extensión
class Notification:
    # Values are persisted and read by the frontend: they stay in Spanish.
    TYPE_JOB_APPLICATION_SELECTED = "POSTULACION_SELECCIONADA"
    TYPE_JOB_APPLICATION_REJECTED = "POSTULACION_RECHAZADA"
    TYPE_EVALUATION_AVAILABLE = "EVALUACION_DISPONIBLE"
    TYPE_CERTIFICATE_ISSUED = "CERTIFICADO_EMITIDO"
    TYPE_NEW_SUGGESTIONS = "NUEVAS_SUGERENCIAS"

    def __init__(self, id=None, recipient_user_id=None, notification_type=None, message=None,
                 metadata=None, is_read=False, created_at=None):
        self.id = id
        self.recipient_user_id = recipient_user_id
        self.notification_type = notification_type
        self.message = message
        self.metadata = metadata or {}
        self.is_read = is_read
        self.created_at = created_at

    def mark_as_read(self):
        self.is_read = True

# src/main/notifications/application/notification_application_service.py — Cerrado a modificación
class NotificationApplicationService:
    def create_notification(self, recipient_user_id, notification_type, message, metadata=None):
        notification = Notification(
            recipient_user_id=recipient_user_id,
            notification_type=notification_type,  # cualquier string funciona — no hay switch/case
            message=message,
            metadata=metadata,
        )
        return self.writer.save(notification)

# Suscripción reactiva en notifications/application/notification_event_handler.py
def on_candidate_rejected(self, event):
    self._notify_intern(
        event.intern_id,
        Notification.TYPE_JOB_APPLICATION_REJECTED,
        "Tu postulación no fue seleccionada",
        {"postulacion_id": event.job_application_id},
    )
```

### 6.4.3 LSP — Liskov Substitution Principle

`SqlAlchemyNotificationRepository` implementa tanto `INotificationWriter` como `INotificationReader`. La misma instancia puede inyectarse en ambos roles sin alterar el comportamiento esperado. Si se creara un `PostgresNotificationRepository` con las mismas interfaces, podría sustituir al actual sin cambiar el ApplicationService ni las rutas.

```python
# src/main/notifications/infrastructure/sqlalchemy_notification_repository.py
class SqlAlchemyNotificationRepository(INotificationWriter, INotificationReader):
    def save(self, notification): ...

    def mark_as_read(self, user_id, notification_id): ...

    def find_by_user_id(self, user_id): ...

    def count_unread(self, user_id): ...

# src/main/notifications/controllers/notification_routes.py
def build_notification_service():
    return container.get_notification_service()
```

### 6.4.4 ISP — Interface Segregation Principle

En lugar de un `INotificationRepository` con 6 métodos, se segregaron dos interfaces especializadas. El ApplicationService las exige en su constructor como dependencias obligatorias separadas; `create_notification` solo usa `writer`, `list_notifications` solo usa `reader`.

```python
# src/main/notifications/domain/i_notification_writer.py — Solo escritura
class INotificationWriter(ABC):
    @abstractmethod
    def save(self, notification):
        pass

    @abstractmethod
    def mark_as_read(self, user_id, notification_id):
        pass

    @abstractmethod
    def mark_all_as_read(self, user_id):
        pass

# src/main/notifications/domain/i_notification_reader.py — Solo lectura
class INotificationReader(ABC):
    @abstractmethod
    def find_by_user_id(self, user_id):
        pass

    @abstractmethod
    def find_unread_by_user_id(self, user_id):
        pass

    @abstractmethod
    def count_unread(self, user_id):
        pass

# src/main/notifications/application/notification_application_service.py
class NotificationApplicationService:
    def __init__(self, writer, reader):
        self.writer = writer    # solo INotificationWriter
        self.reader = reader    # solo INotificationReader

    def create_notification(self, recipient_user_id, notification_type, message, metadata=None):
        notification = Notification(
            recipient_user_id=recipient_user_id,
            notification_type=notification_type,
            message=message,
            metadata=metadata,
        )
        return self.writer.save(notification)   # solo usa writer

    def list_notifications(self, user_id):
        return self.reader.find_by_user_id(user_id)  # solo usa reader
```

### 6.4.5 DIP — Dependency Inversion Principle

`NotificationApplicationService` (alta capa) depende de las abstracciones `INotificationWriter`/`INotificationReader` definidas en la capa de dominio. `SqlAlchemyNotificationRepository` (baja capa) también depende de esas mismas abstracciones al implementarlas. La inyección ocurre en el composition root (`bootstrap/dependencies.py`).

```python
# src/main/notifications/domain/i_notification_writer.py — Abstracción en dominio
class INotificationWriter(ABC):
    @abstractmethod
    def save(self, notification):
        pass

# src/main/notifications/application/notification_application_service.py — Alta capa
class NotificationApplicationService:
    def __init__(self, writer, reader):
        self.writer = writer  # depende de abstracción, no de concreción
        self.reader = reader

    def create_notification(self, recipient_user_id, notification_type, message, metadata=None):
        notification = Notification(
            recipient_user_id=recipient_user_id,
            notification_type=notification_type,
            message=message,
            metadata=metadata,
        )
        return self.writer.save(notification)

# src/main/notifications/infrastructure/sqlalchemy_notification_repository.py — Baja capa
class SqlAlchemyNotificationRepository(INotificationWriter, INotificationReader):
    def save(self, notification):
        model = None
        if notification.id is not None:
            model = db.session.get(NotificationModel, notification.id)

        if model is None:
            model = NotificationModel(
                recipient_user_id=notification.recipient_user_id,
                notification_type=notification.notification_type,
                message=notification.message,
            )
            db.session.add(model)

        model.is_read = notification.is_read
        model.metadata_json = self._dump_json(notification.metadata)

        db.session.commit()
        return self._to_domain(model)

# src/main/notifications/controllers/notification_routes.py — Inyección
def build_notification_service():
    return container.get_notification_service()
```

## 6.5 Domain-Driven Design (DDD)

### 6.5.1 Entidades

Objetos con identidad propia (`id`) y ciclo de vida. Son mutables y encapsulan reglas de negocio.

```python
# src/main/internships/domain/internship.py
class Internship:
    STATUS_IN_PROGRESS = "EN_CURSO"
    STATUS_FINISHED = "FINALIZADA"

    def __init__(self, id=None, job_application_id=None, intern_id=None,
                 status=None, deliverables=None, evaluations=None):
        self.id = id
        self.job_application_id = job_application_id
        self.intern_id = intern_id
        self.status = status or self.STATUS_IN_PROGRESS
        self.deliverables = deliverables or []
        self.evaluations = evaluations or []

    def finish(self):
        if self.status != self.STATUS_IN_PROGRESS:
            raise ConflictError("La práctica ya está finalizada")
        if not self.deliverables:
            raise ConflictError("No se puede finalizar una práctica sin entregables registrados")
        if not any(evaluation.is_approved() for evaluation in self.evaluations):
            raise ConflictError(
                "No se puede finalizar una práctica sin una evaluación aprobada"
            )

        self.status = self.STATUS_FINISHED
        return self
```

### 6.5.2 Objetos de Valor

Inmutables, sin identidad, se comparan por su contenido. Encapsulan conceptos pequeños del dominio.

```python
# src/main/profiles/domain/full_name.py
class FullName:
    def __init__(self, first_names=None, last_names=None):
        self.first_names = first_names
        self.last_names = last_names

    def validate(self):
        first_names = str(self.first_names or "").strip()
        last_names = str(self.last_names or "").strip()
        if not first_names or not last_names:
            raise DomainError("Nombres y apellidos son obligatorios")
        self.first_names = first_names
        self.last_names = last_names
        return self

    def __str__(self):
        return f"{self.first_names} {self.last_names}".strip()

# src/main/profiles/domain/ruc.py
class RUC:
    def __init__(self, number=None):
        self.number = number

    def is_valid(self): ...
```

### 6.5.3 Servicios de Dominio

Operaciones que no pertenecen naturalmente a una sola entidad. Son stateless y coordinan varias entidades o value objects.

```python
# src/main/identity/domain/authentication_domain_service.py
class AuthenticationDomainService:
    def authenticate(self, user, password):
        if user is None:
            return False

        user.login()
        return self.password_hasher.verify(user.password_hash, password)

    def generate_token(self, valid_hours=24):
        expires_at = datetime.now(timezone.utc) + timedelta(hours=valid_hours)
        return ExpiringToken(token_urlsafe(32), expires_at)
```

### 6.5.4 Agregados y Módulos

El agregado raíz `Internship` encapsula `Deliverable` y `Evaluation` como hijos, garantizando invariantes. Los módulos son los bounded contexts del sistema (ver [4.2](#42-bounded-contexts) y [5.4 Context Map](#54-context-map)).

```python
# src/main/internships/domain/internship.py
def upload_deliverable(self, file_name):
    if self.status == self.STATUS_FINISHED:
        raise ConflictError("No se pueden subir entregables a una práctica finalizada")

    deliverable = Deliverable.create(internship_id=self.id, file_name=file_name)
    self.deliverables.append(deliverable)
    return deliverable

def register_evaluation(self, score):
    if self.status == self.STATUS_FINISHED:
        raise ConflictError("No se pueden registrar evaluaciones en una práctica finalizada")

    evaluation = Evaluation.create(internship_id=self.id, score=score)
    self.evaluations.append(evaluation)
    return evaluation
```

```
src/main/                ← un paquete por bounded context
├── identity/            ← autenticación y usuarios
├── profiles/            ← perfiles de practicante y empresa
├── recruitment/         ← convocatorias y postulaciones
├── matching/            ← sugerencias y compatibilidad
├── internships/         ← prácticas, entregables y evaluaciones
├── certification/       ← certificados, QR y PDF
└── notifications/       ← notificaciones
```

### 6.5.5 Fábricas

Encapsulan la creación de objetos complejos. Pueden ser clases dedicadas o métodos estáticos.

```python
# src/main/recruitment/domain/job_posting_factory.py
class JobPostingFactory:
    def create_job_posting(self, company_id, title, required_skills=None, description=None, benefits=None):

        if not company_id:
            raise DomainError("La empresa es obligatoria")
        title = JobPosting.normalize_title(title)
        if required_skills is not None:
            JobPosting.validate_list(required_skills, "Las habilidades requeridas")
        if benefits is not None:
            JobPosting.validate_list(benefits, "Los beneficios")

        job_posting = JobPosting()
        job_posting.company_id = company_id
        job_posting.title = str(title).strip()
        job_posting.description = (
            str(description).strip() if description is not None else None
        )
        job_posting.status = JobPosting.STATUS_DRAFT
        for skill in required_skills or []:
            job_posting.add_required_skill(skill)
        for benefit in benefits or []:
            job_posting.add_benefit(benefit)
        return job_posting

# src/main/internships/domain/deliverable.py — fábrica estática
@staticmethod
def create(internship_id, file_name):
    if not file_name or not str(file_name).strip():
        raise DomainError("Debe adjuntarse un archivo para el entregable")

    return Deliverable(
        internship_id=internship_id,
        file_name=str(file_name).strip(),
        uploaded_at=datetime.now(timezone.utc),
    )
```

### 6.5.6 Repositorios

Interfaces en el dominio que definen el contrato de persistencia; implementaciones concretas en infraestructura.

```python
# src/main/identity/domain/i_user_repository.py
class IUserRepository(ABC):
    @abstractmethod
    def save(self, user):
        pass

    @abstractmethod
    def find_by_email(self, email):
        pass

    @abstractmethod
    def find_by_id(self, user_id):
        pass

# src/main/identity/infrastructure/sqlalchemy_user_repository.py
class SqlAlchemyUserRepository(IUserRepository):
    def save(self, user):
        model = None
        if user.id is not None:
            model = db.session.get(UserModel, user.id)

        if model is None:
            model = UserModel()
            db.session.add(model)

        model.email = user.email
        model.password_hash = user.password_hash
        model.role = user.role
        model.status = user.status
        model.activation_token = user.activation_token
        model.activation_token_expires_at = user.activation_token_expires_at
        model.password_reset_token = user.password_reset_token
        model.password_reset_expires_at = user.password_reset_expires_at

        db.session.commit()
        return self._to_domain(model)
```

### 6.5.7 Arquitectura en Capas

Cada bounded context tiene cuatro capas con dependencias hacia adentro: el dominio no conoce infraestructura ni frameworks (ver [4.9](#49-arquitectura-en-capas-dentro-de-cada-contexto)).

```
src/main/identity/controllers/    ← Blueprint Flask (HTTP + serialización JSON)
src/main/identity/application/     ← Application Services (orquestación de casos de uso)
src/main/identity/infrastructure/  ← repositorios concretos, modelos ORM, email sender
src/main/identity/domain/          ← entidades, VO, servicios de dominio, interfaces de repositorio
src/main/bootstrap/                ← composition root: crea la app y conecta las capas
```

Flujo de ejemplo para registrar un usuario:

```
POST /auth/register  (identity.controllers.auth_routes.register)
  → UserApplicationService.register_user(...)
    → AuthenticationDomainService.generate_password_hash(password)
    → User.register()
    → IUserRepository.save(user)              ← interfaz
      → SqlAlchemyUserRepository.save(...)    ← implementación
        → db.session (SQLAlchemy)
```

---

# 7. Gestión del Proyecto

## 7.1 Tablero Trello

El seguimiento del proyecto se realizó mediante un tablero basado en la metodología **User Story Mapping**, organizado en Trello.

**URL del tablero:** `https://trello.com/b/OvZDZjiX/sistema-de-practicas-pre-profesionales-verificadas-unsa-2026`

<img width="1856" height="818" alt="TableroTrello-ChambeaYa" src="https://github.com/user-attachments/assets/0502f27f-b8a4-43d3-8807-3707745d04c8" />

## 7.2 Tablero GitHub Project (Kanban/Scrum)

La planificación y seguimiento evolutivo del proyecto final (nuevos requisitos, mejoras de arquitectura y correcciones) se gestionan mediante **GitHub Project** e **Issues** vinculados al repositorio:

- **Flujo de columnas:** `TO-DO` → `CURRENT` → `ITERATION` → `IN PROGRESS` → `FIX VALIDATION` → `DONE`.
- **Etiquetas de cambio:** *Nuevos Requisitos* (historias/tareas técnicas), *Mejoras* (refactorizaciones / smells de SonarQube) y *Correcciones* (bugs, vulnerabilidades o defectos).
- **Trazabilidad:** `GitHub Project → Issue (con checklist) → Rama feature/fix/ci desde development → Commits (Ref #id / Fix #id) → Pull Request → GitHub Release`.

## 7.3 Distribución de responsabilidades

| Integrante | Rango asignado | Módulo |
|------------|----------------|--------|
| Omar | 1–5 | Perfil A (Joven) |
| Edú | 6–10 | Perfil A (Joven) |
| Moisés | 1–5 | Perfil B (Empresa) |
| Jhair | 1–6 | Sistema |
| Lorenzo | 6–7 | Perfil B (Empresa) |
| Lorenzo | 1–3 | Product Backlog |
| Roid | 4–8 | Product Backlog |

---

# 8. Tecnologías

| Área | Herramientas |
|------|--------------|
| Lenguaje | Python 3.12 o superior |
| Web y API | API REST con Flask 3, PyJWT (`HS256`), Flask-WTF (CSRF), CORS propio y Flask-Swagger-UI (OpenAPI 3.0.3); cliente web independiente con Flask, plantillas Jinja2, CSS y JavaScript nativo |
| Persistencia | SQLAlchemy, Flask-SQLAlchemy, Alembic, Flask-Migrate, SQLite |
| Documentos | ReportLab (PDF) y QRCode |
| Dependencias y build | Poetry 2.4.3 |
| Pruebas | pytest, pytest-cov, pytest-html, Selenium WebDriver, Postman / Newman, Apache JMeter |
| Calidad y seguridad | Ruff, SonarQube, OWASP ZAP |
| Contenedores y CI/CD | Docker, Docker Compose, Jenkins |

---

# 9. Ejecución local

El proyecto requiere **Python 3.12 o superior** y **Poetry 2.4.3**, la versión registrada en `poetry.lock`.

- `.venv` es el entorno de Python del proyecto. Poetry lo crea dentro del repositorio porque `poetry.toml` configura `virtualenvs.in-project = true`.
- `.env` es un archivo distinto: contiene la configuración local de Flask, como la clave secreta y los datos SMTP. No se sube al repositorio.
- Las dependencias se declaran solo en `pyproject.toml`. Si algún entorno exige un `requirements.txt`, se genera en el momento con `poetry export -f requirements.txt -o requirements.txt` (requiere el plugin `poetry-plugin-export`) y no se versiona.

## 9.1 Instalación y arranque

**Windows (PowerShell):**

```powershell
poetry install
Copy-Item .env.example .env
poetry run flask --app bootstrap.app:create_app db upgrade
poetry run flask --app bootstrap.app:create_app run --debug --port 5000   # terminal 1: API REST
poetry run flask --app client.app:create_app run --debug --port 5001      # terminal 2: cliente
```

**Linux o macOS:**

```bash
poetry install
cp .env.example .env
poetry run flask --app bootstrap.app:create_app db upgrade
poetry run flask --app bootstrap.app:create_app run --debug --port 5000   # terminal 1: API REST
poetry run flask --app client.app:create_app run --debug --port 5001      # terminal 2: cliente
```

El cliente queda en `http://127.0.0.1:5001` y la API REST en `http://127.0.0.1:5000`. Desde el wheel, los mismos procesos se inician con `chambeaya` (API) y `chambeaya-client` (cliente). Para comprobarlos:

```bash
curl http://127.0.0.1:5000/health
# {"service":"ChambeaYa","status":"ok"}
curl -I http://127.0.0.1:5001/
# HTTP/1.1 200 OK
```

**Instalar la versión correcta de Poetry.** Comprueba que `poetry --version` muestre exactamente `2.4.3` antes de instalar las dependencias. En Ubuntu, si la versión del sistema es antigua, instala la requerida con pipx y usa su ruta explícita para no seleccionar la de `/usr/bin/poetry`:

```bash
# El sudo se usa solo para instalar pipx desde los paquetes de Ubuntu.
sudo apt install pipx
pipx ensurepath
pipx install "poetry==2.4.3"
~/.local/bin/poetry --version
~/.local/bin/poetry install
```

En Windows y macOS, instala Poetry 2.4.3 siguiendo la [guía oficial de instalación](https://python-poetry.org/docs/#installation).

## 9.2 Modo demo

La demo usa una base SQLite independiente (`instance/chambeaya-demo.db`) con datos precargados. No modifica `chambeaya.db` ni requiere servicios externos. Los scripts levantan la API REST en `http://127.0.0.1:5000`, en segundo plano, y el cliente en `http://127.0.0.1:5001`, que es el que se abre en el navegador. `Ctrl+C` detiene ambos.

| Sistema | Iniciar | Reiniciar los datos e iniciar |
|---------|---------|-------------------------------|
| Windows (PowerShell) | `.\demo.ps1` | `.\demo.ps1 -Reset` |
| Linux / macOS | `scripts/demo_reset.sh --no-reset` | `scripts/demo_reset.sh` |

El reinicio elimina únicamente `instance/chambeaya-demo.db`, vuelve a aplicar las migraciones y restaura el escenario inicial. Úsalo antes de presentar si en un ensayo se finalizaron prácticas, se emitieron certificados o se modificaron datos.

En el login aparecen accesos rápidos que completan las credenciales:

| Rol | Correo | Contraseña |
|-----|--------|------------|
| Practicante | `practicante@demo.local` | `Demo1234` |
| Empresa | `empresa@demo.local` | `Demo1234` |

La contraseña sale de la variable `DEMO_PASSWORD`. Los scripts la definen como `Demo1234` si no existe. Si ejecutas `flask seed-demo` a mano, agrega `DEMO_PASSWORD=Demo1234` a tu `.env` (ver `.env.example`).

En modo demo los tokens de activación y recuperación se muestran en pantalla, así que no hace falta configurar correo.

### Recorrido recomendado

**1. Vista pública**

1. Mostrar la landing.
2. Abrir la validación pública de certificados.
3. Explicar el registro separado para practicantes y empresas.

**2. Practicante**

1. En el login, pulsar **Practicante** e ingresar.
2. Mostrar el resumen y el perfil verificado de Andrea Quispe.
3. Explorar las convocatorias publicadas.
4. Abrir **Para ti** para mostrar el matching por habilidades.
5. Mostrar las postulaciones seleccionada y pendiente.
6. Abrir la práctica para enseñar el entregable y la evaluación de 85 puntos.
7. Revisar las notificaciones.
8. Cerrar sesión.

**3. Empresa**

1. En el login, pulsar **Empresa** e ingresar.
2. Mostrar las convocatorias publicadas y el borrador editable.
3. Abrir los candidatos de la convocatoria de calidad.
4. Seleccionar al candidato e iniciar una nueva práctica si se desea.
5. Abrir la práctica backend existente.
6. Finalizarla: ya cuenta con entregable y evaluación aprobada.
7. Emitir el certificado y abrir el PDF y el QR.
8. Cerrar sesión.

**4. Certificado público**

1. Copiar el código emitido.
2. Cerrar sesión.
3. Abrir `/verificar-certificado`.
4. Validar el código para demostrar la consulta pública de integridad.

### Problemas frecuentes

- **El puerto 5000 o 5001 está ocupado:** detén la otra aplicación con `Ctrl+C` (o libera con `sudo fuser -k 5000/tcp 5001/tcp` / `docker compose -p chambeaya down`).
- **Error `Failed to fetch` al iniciar sesión o registrar en el navegador:** asegúrate de abrir el cliente en **`http://127.0.0.1:5001`** y **no** en `http://localhost:5001`; `CLIENT_ORIGINS` acepta únicamente `http://127.0.0.1:5001` y la cookie CSRF (`SameSite=Lax`) requiere el mismo host que la API (`127.0.0.1:5000`).
- **Cambió el esquema de la base:** vuelve a iniciar la demo con reinicio (`.\demo.ps1 -Reset` o `scripts/demo_reset.sh`).

## 9.3 Ejecución con Docker Compose

El proyecto incluye `Dockerfile` (multi-stage sobre `python:3.12-slim`) y `docker-compose.yml` para levantar ambos servicios en contenedores sin instalar Python/Poetry en el host:

```bash
docker compose up --build -d
docker compose ps
```

- **API REST:** `http://127.0.0.1:5000/health` (`{"service":"ChambeaYa","status":"ok"}`) y Swagger UI en `http://127.0.0.1:5000/docs/`.
- **Cliente web:** `http://127.0.0.1:5001/`.
- Los datos SQLite y entregables persisten en el volumen nombrado `chambeaya_data` (`/data`). Para detener los contenedores: `docker compose down` (agrega `-v` solo si deseas reiniciar el volumen).

## 9.4 Verificación de correo (SMTP)

Las cuentas nuevas permanecen en estado `pendiente` hasta que el usuario abre el enlace de activación enviado a su correo. Para usar un servidor SMTP real, configura en `.env`:

```env
APP_URL=http://127.0.0.1:5001
MAIL_DELIVERY_MODE=smtp
MAIL_SERVER=smtp.tu-proveedor.com
MAIL_PORT=587
MAIL_USERNAME=tu_usuario_smtp
MAIL_PASSWORD=tu_clave_smtp
MAIL_USE_TLS=true
MAIL_USE_SSL=false
MAIL_SENDER=ChambeaYa <no-reply@tu-dominio.com>
EXPOSE_AUTH_TOKENS=false
```

`APP_URL` debe ser la dirección del **cliente**, desde la que el usuario abre la aplicación. Los enlaces de activación y recuperación, y el QR del certificado, apuntan a sus vistas. Si el correo se abre en otro dispositivo, usa una dirección de red o una URL pública en lugar de `127.0.0.1`.

En los modos `console` y `demo` los tokens pueden exponerse para facilitar las pruebas locales. Ese comportamiento debe permanecer desactivado cuando se envían correos reales.

Para comprobar la conexión después de configurar SMTP:

```bash
poetry run flask --app bootstrap.app:create_app test-email --to tu_correo@gmail.com
```

No uses la contraseña normal de Gmail ni subas el archivo `.env` al repositorio.

---

# 10. Interfaz web

La interfaz es el **cliente**: una app Flask aparte (`src/main/client`, puerto 5001) que solo sirve plantillas Jinja, CSS y JavaScript nativo. No requiere un proceso de compilación adicional y no importa código del backend.

| Ruta | Vista |
|------|-------|
| `/` | Página de presentación |
| `/ingresar` | Inicio de sesión |
| `/registro` | Registro con confirmación y requisitos de contraseña |
| `/activar` | Activación mediante el enlace enviado al correo, y reenvío |
| `/recuperar` | Solicitud de recuperación de contraseña |
| `/restablecer` | Restablecimiento de contraseña |
| `/verificar-certificado` | Validación pública de certificados |
| `/app` | Aplicación autenticada según el rol |

La ruta `/app` detecta el rol de la sesión y presenta únicamente sus funciones:

- **Practicante:** perfil, oportunidades, sugerencias, postulaciones, prácticas, entregables, evaluaciones, certificados y notificaciones.
- **Empresa:** perfil, convocatorias, candidatos, selección, prácticas, evaluaciones, emisión de certificados y notificaciones.

Las vistas consumen los endpoints de la [API REST](#11-api-rest) por HTTP: `common.js` antepone `window.CHAMBEAYA_API_URL` (valor de `API_URL`) a cada ruta, adjunta `Authorization: Bearer <access_token>` desde `sessionStorage`, envía la cookie CSRF con `credentials: "include"` y obtiene el token `X-CSRFToken` desde `GET /auth/csrf-token` en toda escritura. Los links que devuelve la API (entregables, PDF y QR del certificado) se arman con `Chambea.apiUrl()`. Como el cliente no ve el token del usuario en servidor, las redirecciones las hace el JS: `/app` vuelve a `/ingresar` si `/auth/me` responde 401, e `/ingresar` y `/registro` pasan a `/app` si ya hay sesión. Los errores de validación y de autorización se muestran en contexto, y las acciones incluyen estados de carga, confirmaciones y estados vacíos.

**Diseño.** Paleta sobria de azul profundo y grises fríos, con `#0062fc` como color primario, tomado de la identidad gráfica de ChambeaYa. No usa degradados. Las pantallas priorizan tablas, listas y secciones amplias sobre grupos repetitivos de tarjetas, con navegación adaptable para escritorio, tableta y móvil.

| Archivo | Contenido |
|---------|-----------|
| `src/main/client/app.py` · `views.py` | App del cliente y rutas de las vistas |
| `src/main/client/templates/` | Estructura de las vistas |
| `src/main/client/static/css/app.css` | Sistema visual y responsive |
| `src/main/client/static/icons.svg` | Iconografía SVG reutilizable |
| `src/main/client/static/img/` | Logos horizontal y cuadrado |
| `src/main/client/static/js/common.js` | Utilidades y cliente HTTP de la API (URL base, Bearer JWT, cookie CSRF) |
| `src/main/client/static/js/contexts/` | Módulos JS por contexto (`core`, `dashboard`, `profile`, `recruitment`, `matching`, `internships`, `certification`, `notifications`) |
| `src/main/client/static/js/app.js` | Orquestación de la aplicación autenticada |
| `src/main/client/static/js/auth.js` | Flujos de autenticación |
| `src/main/client/static/js/verify.js` | Validación pública de certificados |

---

# 11. API REST

El backend expone una API REST en JSON (Flask, puerto 5000). Todos los endpoints, incluidos los errores, responden JSON y comparten las mismas convenciones de autenticación, CSRF y errores. Por eso la API se puede probar de punta a punta con `curl`, Postman o cualquier cliente HTTP. El navegador la usa desde el cliente (`:5001`) gracias a CORS: solo los orígenes de `CLIENT_ORIGINS` reciben `Access-Control-Allow-Origin` y `Allow-Credentials`, y el preflight `OPTIONS` responde 200.

## 11.1 Documentación OpenAPI 3.0.3 y Swagger UI

La API publica su especificación formal en formato **OpenAPI 3.0.3** desde [`src/main/bootstrap/openapi.py`](src/main/bootstrap/openapi.py), validada automáticamente contra el mapa real de rutas de Flask (`src/test/bootstrap/test_openapi.py`):

- **Documentación interactiva (Swagger UI):** `http://127.0.0.1:5000/docs/` — permite inspeccionar modelos/respuestas y probar cada endpoint directamente desde el navegador:
  1. Obtén el token CSRF en `GET /auth/csrf-token` y el JWT (`access_token`) en `POST /auth/login`.
  2. Pulsa **Authorize** en Swagger UI para configurar `bearerAuth` (pega el `access_token`) y `csrfToken` (`X-CSRFToken`) para las rutas de escritura.
- **Especificación JSON:** `http://127.0.0.1:5000/openapi.json` — declara **49 rutas**, **56 operaciones** y **40 esquemas** de datos, y alimenta también el escaneo activo de OWASP ZAP API Scan en Jenkins.

| Módulo / Tag | Propósito | Modelos / Esquemas clave | Operaciones principales |
|---|---|---|---|
| `Identidad` (`/auth`) | Registro, activación, login JWT y recuperación | `User`, `AuthenticatedUser`, `RegisterRequest`, `LoginRequest`, `ResetPasswordRequest`, `CsrfToken` | `GET /auth/csrf-token`, `POST /auth/register`, `POST /auth/activate`, `POST /auth/login`, `GET /auth/me`, `POST /auth/recover-password`, `POST /auth/reset-password` |
| `Profiles` (`/perfil`) | Perfiles de practicante y empresa, identidad y reputación | `InternProfile`, `InternProfileInput`, `CompanyProfile`, `CompanyProfileInput`, `SkillRequest`, `EducationRequest`, `IdentityRequest`, `Reputation` | `GET /perfil/me`, `PUT /perfil/me`, `PUT /perfil/me/empresa`, `POST /perfil/me/habilidades`, `POST /perfil/me/formacion`, `POST /perfil/me/identidad`, `GET /perfil/me/reputacion` |
| `Recruitment` (`/convocatorias`, `/postulaciones`) | Ciclo de convocatorias (State) y postulaciones | `JobPosting`, `JobPostingInput`, `JobPostingUpdateRequest`, `JobApplication`, `MyJobApplication`, `CandidateApplication` | CRUD `/convocatorias`, `/publicar`, `/cerrar`, `/reabrir`, `/duplicar`, `POST /postulaciones/convocatorias/<id>`, `/seleccionar`, `/rechazar`, `/reconsiderar`, `/cancelar` |
| `Matching` (`/matching`) | Recomendaciones por compatibilidad de habilidades | `Match` | `GET /matching/sugerencias`, `POST /matching/calcular` |
| `Internships` (`/practicas`) | Seguimiento de práctica, entregables y evaluaciones | `Internship`, `Deliverable`, `Evaluation`, `InternshipStartRequest`, `EvaluationRequest`, `DeliverableRequest` | `POST /practicas`, `GET /practicas`, `POST /practicas/<id>/entregables`, `POST /practicas/<id>/evaluar`, `POST /practicas/<id>/finalizar` |
| `Certificación` (`/certificados`) | Emisión idempotente de certificados PDF/QR y verificación | `Certificate`, `CertificateVerification` | `POST /certificados/<id>/emitir`, `GET /certificados/verificar/<codigo>`, `GET /certificados/practica/<id>/pdf`, `GET /certificados/<codigo>/qr` |
| `Notifications` (`/notificaciones`) | Bandeja de avisos internos por eventos de dominio | `Notification`, `UnreadCount`, `MessageResponse` | `GET /notificaciones`, `GET /notificaciones/no-leidas`, `PUT /notificaciones/<id>/leer`, `PUT /notificaciones/leer-todas` |
| `System` (`/health`) | Sonda de salud y esquema transversal de errores | `Health`, `Error` | `GET /health` |

## 11.2 Cómo probar la API (Bearer JWT y CSRF)

1. **Autenticación con Bearer JWT (`HS256`).** `POST /auth/login` devuelve un `access_token` JWT que debe enviarse en la cabecera `Authorization: Bearer $TOKEN` en todos los endpoints protegidos (`@auth_required`).
2. **Token CSRF en escrituras.** Todo `POST`, `PUT`, `PATCH` y `DELETE` exige la cabecera `X-CSRFToken` junto a la cookie de sesión CSRF (`-c cookies.txt -b cookies.txt`). El token se obtiene con `GET /auth/csrf-token` (respuesta `{"csrf_token": "..."}`).
3. **Cuerpo JSON** con `Content-Type: application/json`, salvo la subida de entregables (`multipart/form-data`, campo `archivo`).
4. **Datos de prueba:** `scripts/demo_reset.sh` (o `demo.ps1`) levanta la app con cuentas demo (`practicante@demo.local` y `empresa@demo.local`, contraseña `DEMO_PASSWORD`). En ese modo, registro y recuperación devuelven los tokens (`activation_token`, `password_reset_token`) en la respuesta.

```bash
BASE=http://127.0.0.1:5000
csrf() { curl -s -b cookies.txt -c cookies.txt "$BASE/auth/csrf-token" | python3 -c "import sys, json; print(json.load(sys.stdin)['csrf_token'])"; }

TOKEN=$(curl -s -X POST "$BASE/auth/login" -b cookies.txt -c cookies.txt \
  -H "Content-Type: application/json" -H "X-CSRFToken: $(csrf)" \
  -d '{"email":"empresa@demo.local","password":"Demo1234"}' \
  | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])")
```

## 11.3 Formato de errores y códigos de estado

Todos los errores de la API responden con el mismo cuerpo JSON y un mensaje en español:

```json
{"error": "Convocatoria no encontrada"}
```

| Código | Cuándo | Ejemplo |
|---|---|---|
| 200 / 201 | Consulta o acción correcta / recurso creado | `POST /convocatorias` → 201 |
| 400 | Datos inválidos o faltantes, token CSRF ausente | `{"error": "El título es obligatorio"}` |
| 401 | Sin sesión o credenciales inválidas | `{"error": "No autenticado"}` |
| 403 | Sesión válida, pero sin permiso: el recurso es de otro usuario o el rol no corresponde | `{"error": "La convocatoria no pertenece a esta empresa"}` |
| 404 | El recurso o la ruta no existe | `{"error": "Postulación no encontrada"}` |
| 405 | Método HTTP no permitido en la ruta | `{"error": "Método no permitido para este recurso"}` |
| 409 | El estado actual impide la acción o el recurso ya existe | `{"error": "Solo una convocatoria en borrador puede publicarse"}` |
| 413 | Archivo de más de 10 MB | `{"error": "El archivo excede el límite de 10 MB"}` |
| 500 | Error inesperado; el detalle queda en el log del servidor y no se expone | `{"error": "Error interno del servidor"}` |
| 503 | No se pudo enviar el correo (SMTP) | `{"error": "No se pudo enviar el correo..."}` |

## 11.4 Endpoints por módulo

### Salud

| Método | Ruta | Uso |
|---|---|---|
| GET | `/health` | Comprobar que la aplicación responde |

### Autenticación

| Método | Ruta | Uso |
|---|---|---|
| GET | `/auth/csrf-token` | Obtener el token CSRF para las escrituras |
| POST | `/auth/register` | Registrar empresa o practicante |
| POST | `/auth/activate` | Activar la cuenta |
| POST | `/auth/resend-activation` | Reenviar el enlace de activación |
| POST | `/auth/login` | Iniciar sesión |
| GET | `/auth/me` | Consultar el usuario autenticado |
| POST | `/auth/logout` | Cerrar sesión |
| POST | `/auth/recover-password` | Solicitar recuperación de contraseña |
| POST | `/auth/reset-password` | Cambiar la contraseña con un token |

Los tokens (`activation_token`, `password_reset_token`) se incluyen en la respuesta solo cuando `EXPOSE_AUTH_TOKENS=true` (desarrollo, demo y pruebas). Con SMTP, el token llega dentro del enlace enviado al correo.

```bash
# Registro
curl -X POST "$BASE/auth/register" \
  -b cookies.txt -c cookies.txt \
  -H "Content-Type: application/json" -H "X-CSRFToken: $(csrf)" \
  -d '{"email":"practicante@example.com","password":"Secret123","password_confirmation":"Secret123","tipo":"practicante"}'

# Activación
curl -X POST "$BASE/auth/activate" \
  -b cookies.txt -c cookies.txt \
  -H "Content-Type: application/json" -H "X-CSRFToken: $(csrf)" \
  -d '{"token":"TOKEN_DE_ACTIVACION"}'

# Reenviar el enlace de activación
curl -X POST "$BASE/auth/resend-activation" \
  -b cookies.txt -c cookies.txt \
  -H "Content-Type: application/json" -H "X-CSRFToken: $(csrf)" \
  -d '{"email":"practicante@example.com"}'

# Inicio de sesión (obtiene access_token JWT)
TOKEN=$(curl -s -X POST "$BASE/auth/login" \
  -b cookies.txt -c cookies.txt \
  -H "Content-Type: application/json" -H "X-CSRFToken: $(csrf)" \
  -d '{"email":"practicante@example.com","password":"Secret123"}' \
  | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])")

# Usuario autenticado
curl -H "Authorization: Bearer $TOKEN" "$BASE/auth/me"

# Cierre de sesión
curl -X POST "$BASE/auth/logout" -b cookies.txt -c cookies.txt -H "X-CSRFToken: $(csrf)"

# Solicitud de recuperación de contraseña
curl -X POST "$BASE/auth/recover-password" \
  -b cookies.txt -c cookies.txt \
  -H "Content-Type: application/json" -H "X-CSRFToken: $(csrf)" \
  -d '{"email":"practicante@example.com"}'

# Restablecimiento de contraseña
curl -X POST "$BASE/auth/reset-password" \
  -b cookies.txt -c cookies.txt \
  -H "Content-Type: application/json" -H "X-CSRFToken: $(csrf)" \
  -d '{"token":"TOKEN_DE_RECUPERACION","new_password":"nuevaClave123"}'
```

### Perfiles

| Método | Ruta | Uso |
|---|---|---|
| GET | `/perfil/me` | Obtener el perfil según el tipo de usuario |
| PUT | `/perfil/me` | Crear o actualizar el perfil de practicante |
| PUT | `/perfil/me/empresa` | Crear o actualizar la empresa y validar el RUC |
| POST | `/perfil/me/habilidades` | Añadir una habilidad |
| POST | `/perfil/me/formacion` | Añadir formación educativa |
| POST | `/perfil/me/identidad` | Registrar y verificar DNI o carnet |
| GET | `/perfil/me/reputacion` | Consultar el score de reputación |

```bash
# Perfil del usuario autenticado
curl -H "Authorization: Bearer $TOKEN" "$BASE/perfil/me"

# Crear o actualizar perfil de practicante
curl -X PUT "$BASE/perfil/me" \
  -b cookies.txt -c cookies.txt \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -H "X-CSRFToken: $(csrf)" \
  -d '{"nombres":"Diego","apellidos":"Perez","habilidades":["Python"],"formacion_educativa":["Ingenieria de Sistemas"]}'

# Agregar habilidad
curl -X POST "$BASE/perfil/me/habilidades" \
  -b cookies.txt -c cookies.txt \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -H "X-CSRFToken: $(csrf)" \
  -d '{"habilidad":"Flask"}'

# Agregar formación educativa
curl -X POST "$BASE/perfil/me/formacion" \
  -b cookies.txt -c cookies.txt \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -H "X-CSRFToken: $(csrf)" \
  -d '{"formacion":"UNSA"}'

# Registrar y verificar identidad
curl -X POST "$BASE/perfil/me/identidad" \
  -b cookies.txt -c cookies.txt \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -H "X-CSRFToken: $(csrf)" \
  -d '{"dni":"12345678","carnet_universitario":"20260001"}'

# Consultar score de reputación
curl -H "Authorization: Bearer $TOKEN" "$BASE/perfil/me/reputacion"
```

### Convocatorias y matching

| Método | Ruta | Uso |
|---|---|---|
| GET | `/convocatorias?q=python` | Buscar convocatorias publicadas |
| GET | `/convocatorias/<id>` | Ver una convocatoria publicada |
| GET | `/convocatorias/mis` | Listar las convocatorias de la empresa |
| POST | `/convocatorias` | Crear un borrador |
| PUT | `/convocatorias/<id>` | Editar un borrador propio |
| DELETE | `/convocatorias/<id>` | Eliminar un borrador propio |
| POST | `/convocatorias/<id>/publicar` | Publicar un borrador |
| POST | `/convocatorias/<id>/cerrar` | Cerrar una convocatoria |
| POST | `/convocatorias/<id>/reabrir` | Reabrir una convocatoria cerrada (vuelve a publicada) |
| POST | `/convocatorias/<id>/duplicar` | Duplicar como nuevo borrador ("Copia de …") |
| GET | `/matching/sugerencias` | Calcular sugerencias sin persistir |
| POST | `/matching/calcular` | Calcular y guardar sugerencias |

El matching compara habilidades sin distinguir mayúsculas y solo considera convocatorias publicadas.

### Postulaciones

| Método | Ruta | Uso |
|---|---|---|
| POST | `/postulaciones/convocatorias/<id>` | Postular a una convocatoria |
| GET | `/postulaciones/me` | Listar las postulaciones del practicante |
| POST | `/postulaciones/<id>/cancelar` | Retirar una postulación pendiente (practicante) |
| GET | `/postulaciones/convocatorias/<id>` | Listar los candidatos de la empresa |
| POST | `/postulaciones/<id>/seleccionar` | Seleccionar a un candidato |
| POST | `/postulaciones/<id>/rechazar` | Rechazar a un candidato |
| POST | `/postulaciones/<id>/reconsiderar` | Devolver a pendiente una postulación seleccionada o rechazada, si aún no se inició la práctica |

No se permiten postulaciones duplicadas. Al seleccionar a un candidato, las demás postulaciones pendientes de la convocatoria se rechazan.

### Prácticas, entregables y evaluaciones

| Método | Ruta | Uso |
|---|---|---|
| POST | `/practicas` | Iniciar una práctica desde una postulación seleccionada |
| GET | `/practicas` | Listar las prácticas visibles para el usuario |
| GET | `/practicas/<id>` | Consultar una práctica autorizada |
| POST | `/practicas/<id>/entregables` | Subir PDF, DOC, DOCX o ZIP (máx. 10 MB) |
| GET | `/practicas/<id>/entregables` | Historial de entregables |
| GET | `/practicas/<id>/entregables/<id>/archivo` | Descargar un entregable |
| DELETE | `/practicas/<id>/entregables/<id>` | Eliminar un entregable |
| POST | `/practicas/<id>/evaluar` | Registrar una evaluación de 0 a 100 |
| GET | `/practicas/<id>/evaluaciones` | Historial de evaluaciones |
| DELETE | `/practicas/<id>/evaluaciones/<id>` | Eliminar una evaluación (empresa) |
| POST | `/practicas/<id>/finalizar` | Finalizar la práctica |

Para finalizar se exige al menos un entregable y una evaluación aprobada (puntaje mínimo: 60).

```bash
# Subir un entregable (en PowerShell usa curl.exe y ` para continuar la línea)
curl -X POST "$BASE/practicas/1/entregables" \
  -b cookies.txt -H "Authorization: Bearer $TOKEN" -H "X-CSRFToken: $(csrf)" \
  -F "archivo=@informe.pdf"
```

### Notificaciones y certificados

| Método | Ruta | Uso |
|---|---|---|
| GET | `/notificaciones` | Listar las notificaciones propias |
| GET | `/notificaciones/no-leidas` | Contar las no leídas |
| PUT | `/notificaciones/<id>/leer` | Marcar una notificación propia como leída |
| PUT | `/notificaciones/leer-todas` | Marcar todas como leídas |
| POST | `/certificados/<practica_id>/emitir` | Emitir el certificado |
| GET | `/certificados/practica/<practica_id>` | Consultar un certificado autorizado |
| GET | `/certificados/verificar/<codigo>` | Verificación pública |
| GET | `/certificados/practica/<practica_id>/pdf` | Descargar el PDF |
| GET | `/certificados/<codigo>/qr` | Descargar el QR |

La emisión es idempotente: una práctica tiene como máximo un certificado. La verificación comprueba tanto el QR como la integridad del contenido persistido.

---

# 12. Persistencia y migraciones

- La base SQLite de desarrollo vive en `instance/chambeaya.db`, y la de la demo en `instance/chambeaya-demo.db`.
- Los entregables subidos se guardan en `instance/uploads/entregables`.
- Las claves foráneas de SQLite se habilitan en cada conexión.
- La revisión `9f12c0a8d4e1` completa el esquema de todas las funcionalidades.
- `instance/` está ignorado por Git y no debe versionarse.

El entorno de migraciones está en `src/main/bootstrap/migrations`. Ejecuta los comandos desde el entorno Poetry del proyecto:

```bash
# Crear una migración después de modificar modelos
poetry run flask --app bootstrap.app:create_app db migrate -m "descripcion del cambio"

# Aplicar migraciones
poetry run flask --app bootstrap.app:create_app db upgrade

# Revertir la última migración
poetry run flask --app bootstrap.app:create_app db downgrade
```

Para reiniciar la base de desarrollo, detén la aplicación, elimina únicamente `instance/chambeaya.db` y vuelve a ejecutar `db upgrade`.

---

# 13. Pruebas

La suite está en `src/test/` y se divide por bounded context. Las pruebas de API con Postman / Newman están aparte, en la carpeta `postman/` de la raíz (ver más abajo).

| Carpeta | Tipo | Necesita la app levantada |
|---------|------|---------------------------|
| `identity/`, `profiles/`, `recruitment/`, `matching/`, `internships/`, `certification/`, `notifications/`, `shared/` | Unitarias y de repositorio (dominio, aplicación e infraestructura de cada contexto) | No |
| `architecture/` | Reglas del monolito modular: dependencias entre contextos y capas, ciclos, FK y `relationship()` entre contextos, dependencias obligatorias (ver [§5.5](#55-reglas-de-dependencia-verificadas)) | No |
| `bootstrap/` | Integración: app, contenedor, manejo de errores, CORS, OpenAPI y flujos HTTP completos con SQLite en memoria | No |
| `client/` | Cliente web: vistas, plantillas y assets estáticos | No |
| `functional/` | Funcionales de caja negra con Selenium | Sí, en modo demo |

pytest descubre tanto las clases `unittest.TestCase` como las pruebas pytest. Los comandos funcionan igual en PowerShell, Linux y macOS.

**Unitarias e integración** (no requieren navegador ni app):

```sh
poetry run pytest --ignore=src/test/functional
```

**Con cobertura.** El XML lo usa SonarQube; el HTML es para revisarla en el navegador:

```sh
poetry run pytest --ignore=src/test/functional --cov --cov-report=xml --cov-report=html
# reports/coverage.xml y reports/htmlcov/index.html
```

**Funcionales (Selenium).** Primero levanta la [demo](#92-modo-demo) en otra terminal y luego ejecuta:

```sh
poetry run pytest src/test/functional
```

La guía completa de las funcionales (Page Objects, reportes HTML, casos de prueba y cómo usar otra URL) está en [`src/test/functional/README.md`](src/test/functional/README.md).

**Pruebas de API (Postman / Newman + BDD).** La colección [`postman/ChambeaYa.postman_collection.json`](postman/ChambeaYa.postman_collection.json) y su especificación [`postman/especificaciones-bdd.md`](postman/especificaciones-bdd.md) recorren 42 escenarios de extremo a extremo validando códigos HTTP, valores de negocio y tiempos de respuesta (`max_response_ms`, por defecto `2000` ms). Con la demo levantada en `:5000`:

```sh
npx newman run postman/ChambeaYa.postman_collection.json -e postman/ChambeaYa.postman_environment.json
```

O usando la misma imagen Docker empleada en Jenkins CI:

```sh
docker run --rm --network host --user "$(id -u):$(id -g)" -v "$PWD:/etc/newman" \
  postman/newman:6-alpine run postman/ChambeaYa.postman_collection.json \
  -e postman/ChambeaYa.postman_environment.json \
  --env-var "base_url=http://127.0.0.1:5000" \
  --reporters cli,junit --reporter-junit-export reports/newman.xml
```

`poetry run pytest` sin argumentos ejecuta **toda** la suite, funcionales incluidas, así que necesita la demo levantada.

---

# 14. Integración y despliegue continuo (Jenkins)

El pipeline declarativo está definido en el [`Jenkinsfile`](Jenkinsfile) de la raíz del proyecto. Se ejecuta en un agente Linux con Docker y se dispara automáticamente ante eventos de *push* mediante `triggers { githubPush() }` (Webhook de GitHub en `/github-webhook/`) o manualmente desde Jenkins.

```mermaid
flowchart LR
    gh["GitHub Push<br/>(Webhook)"] --> s1["1. Build<br/>(Poetry wheel)"]
    s1 --> s2["2. Pruebas unitarias<br/>y arquitectura (pytest)"]
    s2 --> s3["3. Análisis estático<br/>(SonarQube)"]
    s3 --> s4["4. Quality Gate<br/>(5 min)"]
    s4 --> s5["5. Staging efímero<br/>(:5002 / :5003)"]
    s5 --> s6["6. Rendimiento<br/>(JMeter)"]
    s6 --> s7["7. Funcionales<br/>(Selenium)"]
    s7 --> s8["8. API BDD<br/>(Postman/Newman)"]
    s8 --> s9["9. Seguridad<br/>(OWASP ZAP)"]
    s9 --> s10["10. Despliegue Docker<br/>(:5000 / :5001 + rollback)"]
    s10 -. "si DOCKER_REPO != ''" .-> s11["11. Publicar imagen<br/>(Docker Hub)"]
```

## 14.1 Visión general, trigger y variables del Jenkinsfile

- **Concurrencia (`options`):** `timestamps()` y `disableConcurrentBuilds()` garantizan un único build a la vez, ya que tanto el staging (`:5002`/`:5003`) como el despliegue final (`:5000`/`:5001`) usan puertos fijos en el host.
- **Disparador (`triggers`):** `githubPush()` escucha notificaciones del Webhook de GitHub sobre las ramas configuradas en el Job (`*/development` y `*/main`).
- **Entorno (`environment`):** `POETRY_VIRTUALENVS_IN_PROJECT='true'`, `APP_PORT='5000'`, `APP_CLIENT_PORT='5001'`, `STAGING_PORT='5002'`, `STAGING_CLIENT_PORT='5003'` (y opcionalmente `DOCKER_REPO` para habilitar el push a Docker Hub).
- **Limpieza (`post { always }`):** al terminar (éxito o fallo), detiene los procesos de `.staging/*.pid` y ejecuta `cleanWs()` para limpiar el workspace temporal.

### Etapas del pipeline

| # | Etapa | Herramienta / Artefacto | Descripción | Si falla |
|---|---|---|---|---|
| 1 | [Build (Poetry)](#142-construcción-automática-poetry) | Poetry `2.4.3` · `dist/*.whl` | Crea `.poetry-venv`, instala dependencias desde `poetry.lock`, empaqueta wheel/tar.gz (`poetry build`) y archiva `dist/*` con `fingerprint: true`. | Se detiene |
| 2 | [Pruebas unitarias](#143-pruebas-unitarias-arquitectura-y-cobertura-pytest) | `pytest` · `reports/junit.xml` · `reports/coverage.xml` | Ejecuta las 567 pruebas unitarias, arquitectura (`src/test/architecture/`) e integración (`--ignore=src/test/functional`) y genera JUnit + cobertura XML. | Se detiene |
| 3 | [Análisis SonarQube](#144-análisis-estático-y-quality-gate-sonarqube) | `sonar-scanner` · `sonar-project.properties` | Envía métricas de código, duplicación, complejidad y cobertura (`reports/coverage.xml`) al servidor `SonarQube`. | Se detiene |
| 4 | [Quality Gate](#144-análisis-estático-y-quality-gate-sonarqube) | Webhook SonarQube → Jenkins | Espera el veredicto del Quality Gate (`waitForQualityGate abortPipeline: true`) con timeout de 5 minutos. | Se detiene |
| 5 | [Staging efímero](#145-staging-efímero) | `scripts/ci/deploy.sh` | Despliega el wheel en `$WORKSPACE/.staging` con BD SQLite nueva en `127.0.0.1:5002` (API) y `127.0.0.1:5003` (cliente). | Se detiene |
| 6 | [Pruebas de rendimiento (JMeter)](#146-pruebas-de-performance-jmeter) | Apache JMeter · `reports/jmeter.jtl` · `reports/jmeter-html/` | Adapta el JMX (`prepare_jmeter_plan.py`), ejecuta en modo no gráfico contra `:5002` y valida con `check_jmeter_results.py` (0 fallos, >0 muestras). | Se detiene |
| 7 | [Pruebas funcionales (Selenium)](#147-pruebas-funcionales-selenium) | Selenium WebDriver · `reports/functional.xml` · `reports/functional.html` | Ejecuta las 39 pruebas E2E en Chrome headless contra `:5003`/`:5002` usando Page Objects y archiva reporte HTML autocontenido. | Se detiene |
| 8 | [Pruebas de API (Postman/Newman)](#148-pruebas-de-api-postman-y-newman) | `postman/newman:6-alpine` · `reports/newman.xml` | Ejecuta los 42 escenarios BDD de `postman/` contra `:5002`, validando códigos HTTP, valores de negocio y tiempos de respuesta (`max_response_ms`). | Se detiene |
| 9 | [OWASP ZAP Client y API Scan](#149-pruebas-de-seguridad-owasp-zap) | `ghcr.io/zaproxy/zaproxy:stable` · `reports/zap-*.{html,json}` | Ejecuta `zap-baseline.py` sobre el cliente (`:5003`) y `zap-api-scan.py` sobre `/openapi.json` (`:5002`). `check_zap_reports.py` bloquea ante alertas **High**. | Se detiene y no despliega |
| 10 | [Despliegue](#1410-gestión-de-entrega-y-despliegue-docker-y-docker-hub) | Docker + `docker compose` · `scripts/ci/deploy_docker.sh` | Construye la imagen multi-stage (`Dockerfile`), respalda SQLite en `chambeaya_data` y levanta `api` (`:5000`) y `client` (`:5001`). | Rollback automático a `:previous` |
| 11 | [Publicar imagen (Docker Hub)](#1410-gestión-de-entrega-y-despliegue-docker-y-docker-hub) | `docker push` *(condicional)* | Se ejecuta solo si `DOCKER_REPO` no está vacío; autentica con `dockerhub-creds` y publica `:build-<N>` y `:latest`. | Se detiene |

## 14.2 Construcción Automática (Poetry)

El pipeline crea un entorno aislado `.poetry-venv` en el workspace e instala exactamente `poetry==2.4.3` (sin requerir instalaciones globales para el usuario `jenkins`), ejecuta `poetry install --no-interaction` respetando `poetry.lock` y genera el paquete distribuible (`.whl` y `.tar.gz`) mediante `poetry build`. Al finalizar, archiva `dist/*` con `fingerprint: true` para reutilizar el mismo artefacto en staging.

## 14.3 Pruebas Unitarias, Arquitectura y Cobertura (pytest)

Ejecuta `.poetry-venv/bin/poetry run pytest --ignore=src/test/functional --junitxml=reports/junit.xml --cov --cov-report=xml`. Además de las pruebas de dominio, aplicación, repositorio e integración, valida automáticamente las reglas del monolito modular (`src/test/architecture/`: aislamiento entre *bounded contexts*, ausencia de FKs y relaciones cruzadas, y dependencias obligatorias). Publica los resultados en Jenkins con `junit 'reports/junit.xml'` y genera `reports/coverage.xml` para SonarQube.

## 14.4 Análisis Estático y Quality Gate (SonarQube)

- **Análisis SonarQube:** la etapa 3 ejecuta `sonar-scanner` dentro de `withSonarQubeEnv('SonarQube')` usando `sonar-project.properties` (Python 3.12, cobertura `reports/coverage.xml` y exclusiones para migraciones, cliente JS estático y entrypoints).
- **Quality Gate:** la etapa 4 invoca `waitForQualityGate abortPipeline: true` con timeout máximo de 5 minutos esperando el webhook de SonarQube; si no supera el umbral de calidad, el pipeline se detiene antes de desplegar en staging.

## 14.5 Staging Efímero

La etapa 5 ejecuta `scripts/ci/deploy.sh "$WORKSPACE/.staging" "$STAGING_PORT" "$STAGING_CLIENT_PORT"`, levantando una instancia desechable con base SQLite nueva en `127.0.0.1:5002` (API REST) y `127.0.0.1:5003` (cliente web), cargada con `db upgrade` y `seed-demo`. Así las pruebas de carga, E2E, API y escaneo activo de seguridad nunca afectan la base real del servidor.

## 14.6 Pruebas de Performance (JMeter)

JMeter guarda los resultados en `reports/jmeter.jtl` y el tablero HTML en `reports/jmeter-html/`. En CI `scripts/ci/prepare_jmeter_plan.py` desactiva los listeners gráficos en una copia temporal del plan para ejecutar las pruebas en modo no gráfico; el archivo JMX original se conserva para abrirlo desde la interfaz gráfica. Finalmente `scripts/ci/check_jmeter_results.py` falla el build si no hubo muestras o si alguna muestra falló.

En cada agente que ejecute las pruebas de rendimiento se requiere Apache JMeter 5.6.3 y la variable `JMETER_HOME` apuntando a su carpeta raíz (`$JMETER_HOME/bin/jmeter`).

## 14.7 Pruebas Funcionales (Selenium)

Ejecuta `poetry run pytest src/test/functional` contra el cliente de staging (`CHAMBEAYA_BASE_URL=http://127.0.0.1:5003`) preparando datos vía API (`CHAMBEAYA_API_URL=http://127.0.0.1:5002`). Recorre 39 pruebas E2E en Chrome headless con el patrón Page Object (registro, login, recuperación, perfiles, convocatorias y postulaciones) y genera `reports/functional.xml` y `reports/functional.html`.

## 14.8 Pruebas de API (Postman y Newman)

Corre en contenedor `postman/newman:6-alpine` con `--network host --user "$(id -u):$(id -g)"` (evita problemas de permisos de archivos en `reports/`), montando el workspace en `/etc/newman` contra `http://127.0.0.1:$STAGING_PORT`. Recorre en orden los 42 escenarios BDD de `postman/ChambeaYa.postman_collection.json`, validando códigos HTTP, valores de negocio y tiempos de respuesta (`max_response_ms`), y publica `reports/newman.xml` con el plugin JUnit (`allowEmptyResults: true`).

## 14.9 Pruebas de Seguridad (OWASP ZAP)

ZAP utiliza Docker con `--network host` para acceder a los puertos loopback del staging, por lo que el agente Jenkins debe ejecutarse en Linux y tener Docker disponible.

El análisis comprende dos procesos:

- **Baseline (cliente):** rastrea el cliente (`:5003`) mediante el spider tradicional durante un máximo de un minuto y aplica reglas pasivas sin enviar ataques (`-d` para detalle).
- **API Scan:** importa `http://127.0.0.1:5002/openapi.json` (generado desde los blueprints registrados) y ejecuta un análisis activo (`maxScanDurationInMins=5`) sobre las operaciones descritas. Al correr contra el staging efímero, los payloads de prueba nunca tocan la base de datos de producción.

Los reportes `zap-client.{html,json}` y `zap-api.{html,json}` se archivan siempre en el build. `scripts/ci/check_zap_reports.py` inspecciona ambos JSON y rechaza el pipeline únicamente si detecta alertas de severidad **High** (`riskcode == 3`).

## 14.10 Gestión de Entrega y Despliegue (Docker y Docker Hub)

- **Imagen Docker (`Dockerfile`):** construcción *multi-stage* sobre `python:3.12-slim` (Poetry genera el `.whl` y la etapa *runtime* lo instala en `/opt/chambeaya/venv` ejecutando bajo el usuario no-root `chambeaya` con `/opt/chambeaya/venv/lib/instance` enlazado a `/data`).
- **Orquestación (`docker-compose.yml`):** levanta dos servicios conectados a loopback (`api` en `127.0.0.1:5000` y `client` en `127.0.0.1:5001`), con volumen nombrado `chambeaya_data:/data` para persistir SQLite y entregables, migraciones automáticas (`flask db upgrade` + `flask seed-demo`) y *healthchecks* en `/health` y `/`.
- **Respaldo y rollback (`scripts/ci/deploy_docker.sh`):** detiene PIDs heredados si existieran, etiqueta la imagen estable actual como `:previous`, respalda `/data/chambeaya.db` a `/data/chambeaya.db.bak` dentro del volumen y recrea los contenedores; si los *healthchecks* fallan dentro de 30 s, muestra logs, restaura la base de datos y levanta nuevamente `:previous`.
- **Publicación opcional en Docker Hub:** si la variable de entorno `DOCKER_REPO` (por ejemplo `<usuario>/chambeaya`) y la credencial `dockerhub-creds` (*Username with password*) están definidas en Jenkins, la etapa 11 autentica con `docker login` y publica los tags `:build-<N>` y `:latest`.

El servidor se ejecuta en modo demo y únicamente en localhost, debido a que `ProductionConfig` exige cookies `Secure` (HTTPS).

## 14.11 Gestión de Issues y Trazabilidad

Cada cambio en el pipeline nace de un Issue en **GitHub Project** (columnas `TO-DO` → `CURRENT` → `ITERATION` → `IN PROGRESS` → `FIX VALIDATION` → `DONE`) y se integra mediante ramas desde `development` con commits vinculados (`Ref #id` / `Fix #id`) y Pull Requests revisados antes de promover a `main` y publicar un **GitHub Release** (`v1.0.0`, `v1.1.0`, …).

## 14.12 Configuración necesaria en Jenkins

- **Requisitos del agente:** Python 3, Java y Git. El pipeline instala Poetry en el espacio de trabajo. Para ejecutar Newman, OWASP ZAP y el despliegue en contenedores también se necesita Linux, Docker (`jenkins` en el grupo `docker`) y Docker Compose (`docker compose`).
- **Plugins:** instala **GitHub**, **SonarQube Scanner**, **JUnit**, **Pipeline**, **Workspace Cleanup** y **Timestamper**.
- **Servidor SonarQube:** en **Manage Jenkins → System → SonarQube servers**, configura un servidor llamado `SonarQube`, con su URL accesible desde el agente y una credencial de tipo `Secret text` con el token de análisis. Utiliza esa misma URL en `sonar.host.url` dentro de `sonar-project.properties`.
- **SonarQube Scanner:** en **Manage Jenkins → Tools**, configura un SonarQube Scanner con el nombre `sonar-scanner`. La clave del proyecto debe coincidir con `sonar.projectKey` en `sonar-project.properties`.
- **JMeter:** instala Apache JMeter 5.6.3 y define `JMETER_HOME` en los agentes que ejecuten las pruebas de rendimiento.
- **Docker Hub (opcional):** agrega en **Manage Jenkins → Credentials** la credencial `dockerhub-creds` (*Username with password* con tu Access Token) y define la variable global `DOCKER_REPO=<usuario>/chambeaya`.
- **Webhooks:**
  - **SonarQube:** configura un webhook hacia `http://<jenkins>/sonarqube-webhook/`. En Jenkins, **Manage Jenkins → System → Jenkins Location → Jenkins URL** debe contener una dirección accesible desde SonarQube (si es local, desactiva **Enable local webhooks validation**).
  - **GitHub:** configura un webhook en el repositorio hacia `http://<jenkins>/github-webhook/` para disparar el pipeline automáticamente con cada *push* (en entornos locales detrás de NAT se puede reenviar con `npx smee-client@2 -u <canal_smee> -t http://localhost:8081/github-webhook/`).
- **Trabajo Jenkins:** crea un trabajo de tipo *Pipeline script from SCM*, selecciona el repositorio y configura **Branches to build** con `*/development` y `*/main`, estableciendo `Jenkinsfile` como *Script Path*. Activa el disparador **GitHub hook trigger for GITScm polling** (respaldado por `triggers { githubPush() }` en el `Jenkinsfile`).