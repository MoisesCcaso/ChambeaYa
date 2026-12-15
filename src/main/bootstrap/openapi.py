"""OpenAPI contract for the Flask REST API and its Swagger UI document source."""

import re

from flask import jsonify, request


API_BLUEPRINTS = {
    "auth",
    "certificado",
    "convocatoria",
    "health",
    "matching",
    "notificacion",
    "perfil",
    "postulacion",
    "practica",
}
HTTP_METHODS = {"get", "post", "put", "patch", "delete"}
PATH_PARAMETER = re.compile(r"<(?:(\w+):)?(\w+)(?:\([^<>]*\))?>")


def _ref(schema_name):
    return {"$ref": f"#/components/schemas/{schema_name}"}


def _property(property_type, **options):
    return {"type": property_type, **options}


SCHEMAS = {
    "Error": {
        "type": "object",
        "required": ["error"],
        "properties": {"error": _property("string", description="Mensaje del error.")},
        "additionalProperties": False,
    },
    "User": {
        "type": "object",
        "required": ["id", "email", "tipo", "estado"],
        "properties": {
            "id": _property("integer", format="int64"),
            "email": _property("string", format="email"),
            "tipo": _property("string", enum=["practicante", "empresa"]),
            "estado": _property("string"),
            "activation_token": _property("string"),
        },
        "additionalProperties": False,
    },
    "AuthenticatedUser": {
        "type": "object",
        "required": ["id", "email", "tipo", "estado", "access_token"],
        "properties": {
            "id": _property("integer", format="int64"),
            "email": _property("string", format="email"),
            "tipo": _property("string", enum=["practicante", "empresa"]),
            "estado": _property("string"),
            "access_token": _property(
                "string", description="JWT firmado para usar como Bearer token."
            ),
        },
        "additionalProperties": False,
    },
    "JobPosting": {
        "type": "object",
        "required": [
            "id", "empresa_id", "titulo", "descripcion", "estado",
            "habilidades_requeridas", "beneficios", "fecha_publicacion", "fecha_cierre",
        ],
        "properties": {
            "id": _property("integer", format="int64"),
            "empresa_id": _property("integer", format="int64"),
            "titulo": _property("string"),
            "descripcion": _property("string", nullable=True),
            "estado": _property("string", enum=["borrador", "publicada", "cerrada"]),
            "habilidades_requeridas": _property("array", items=_property("string")),
            "beneficios": _property("array", items=_property("string")),
            "fecha_publicacion": _property("string", format="date-time", nullable=True),
            "fecha_cierre": _property("string", format="date-time", nullable=True),
        },
        "additionalProperties": False,
    },
    "JobPostingInput": {
        "type": "object",
        "required": ["titulo"],
        "properties": {
            "titulo": _property("string", minLength=1),
            "descripcion": _property("string", nullable=True),
            "habilidades_requeridas": _property(
                "array", items=_property("string"), default=[]
            ),
            "beneficios": _property("array", items=_property("string"), default=[]),
        },
        "additionalProperties": False,
    },
    "JobPostingUpdateRequest": {
        "type": "object",
        "properties": {
            "titulo": _property("string", minLength=1),
            "descripcion": _property("string", nullable=True),
            "habilidades_requeridas": _property("array", items=_property("string")),
            "beneficios": _property("array", items=_property("string")),
        },
        "additionalProperties": False,
    },
    "JobApplication": {
        "type": "object",
        "required": ["id", "convocatoria_id", "practicante_id", "estado"],
        "properties": {
            "id": _property("integer", format="int64"),
            "convocatoria_id": _property("integer", format="int64"),
            "practicante_id": _property("integer", format="int64"),
            "estado": _property("string"),
        },
        "additionalProperties": False,
    },
    "MyJobApplication": {
        "type": "object",
        "required": [
            "id", "convocatoria_id", "practicante_id", "estado", "convocatoria",
        ],
        "properties": {
            "id": _property("integer", format="int64"),
            "convocatoria_id": _property("integer", format="int64"),
            "practicante_id": _property("integer", format="int64"),
            "estado": _property("string"),
            "convocatoria": {
                "type": "object",
                "nullable": True,
                "required": ["id", "titulo", "estado"],
                "properties": {
                    "id": _property("integer", format="int64"),
                    "titulo": _property("string"),
                    "estado": _property("string"),
                },
            },
        },
        "additionalProperties": False,
    },
    "CandidateApplication": {
        "type": "object",
        "required": [
            "id", "convocatoria_id", "practicante_id", "estado",
            "practicante", "practica_iniciada",
        ],
        "properties": {
            "id": _property("integer", format="int64"),
            "convocatoria_id": _property("integer", format="int64"),
            "practicante_id": _property("integer", format="int64"),
            "estado": _property("string"),
            "practicante": {
                "type": "object",
                "nullable": True,
                "required": [
                    "id", "nombres", "apellidos", "habilidades",
                    "score_reputacion", "identidad_verificada",
                ],
                "properties": {
                    "id": _property("integer", format="int64"),
                    "nombres": _property("string", nullable=True),
                    "apellidos": _property("string", nullable=True),
                    "habilidades": _property("array", items=_property("string")),
                    "score_reputacion": _property("number", format="float"),
                    "identidad_verificada": _property("boolean"),
                },
            },
            "practica_iniciada": _property("boolean"),
        },
        "additionalProperties": False,
    },
    "InternProfile": {
        "type": "object",
        "required": [
            "id", "usuario_id", "nombres", "apellidos", "dni", "carnet_universitario",
            "habilidades", "formacion_educativa", "score_reputacion", "identidad_verificada",
        ],
        "properties": {
            "id": _property("integer", format="int64"),
            "usuario_id": _property("integer", format="int64"),
            "nombres": _property("string", nullable=True),
            "apellidos": _property("string", nullable=True),
            "dni": _property("string", nullable=True),
            "carnet_universitario": _property("string", nullable=True),
            "habilidades": _property("array", items=_property("string")),
            "formacion_educativa": _property("array", items=_property("string")),
            "score_reputacion": _property("number", format="float"),
            "identidad_verificada": _property("boolean"),
        },
        "additionalProperties": False,
    },
    "InternProfileInput": {
        "type": "object",
        "properties": {
            "nombres": _property("string"),
            "apellidos": _property("string"),
            "dni": _property("string", nullable=True, pattern="^[0-9]{8}$"),
            "carnet_universitario": _property("string", nullable=True, minLength=4),
            "habilidades": _property("array", items=_property("string")),
            "formacion_educativa": _property("array", items=_property("string")),
        },
        "additionalProperties": False,
    },
    "CompanyProfile": {
        "type": "object",
        "required": ["id", "usuario_id", "razon_social", "ruc", "verificada"],
        "properties": {
            "id": _property("integer", format="int64"),
            "usuario_id": _property("integer", format="int64"),
            "razon_social": _property("string", nullable=True),
            "ruc": _property("string", nullable=True),
            "verificada": _property("boolean"),
        },
        "additionalProperties": False,
    },
    "CompanyProfileInput": {
        "type": "object",
        "properties": {
            "razon_social": _property(
                "string",
                minLength=1,
                description="Obligatoria al registrar o actualizar el perfil.",
            ),
            "ruc": _property(
                "string",
                pattern="^(10|15|17|20)[0-9]{9}$",
                description="RUC peruano de 11 dígitos con dígito verificador SUNAT válido.",
            ),
        },
        "additionalProperties": False,
    },
    "Match": {
        "type": "object",
        "required": [
            "practicante_id", "convocatoria_id", "score_compatibilidad", "es_compatible",
            "habilidades_coincidentes", "convocatoria",
        ],
        "properties": {
            "practicante_id": _property("integer", format="int64"),
            "convocatoria_id": _property("integer", format="int64"),
            "score_compatibilidad": _property("number", format="float"),
            "es_compatible": _property("boolean"),
            "habilidades_coincidentes": _property("array", items=_property("string")),
            "convocatoria": {
                "type": "object",
                "nullable": True,
                "required": ["id", "titulo", "descripcion", "beneficios"],
                "properties": {
                    "id": _property("integer", format="int64"),
                    "titulo": _property("string"),
                    "descripcion": _property("string"),
                    "beneficios": _property("array", items=_property("string")),
                },
            },
        },
        "additionalProperties": False,
    },
    "Internship": {
        "type": "object",
        "required": ["id", "postulacion_id", "practicante_id", "estado"],
        "properties": {
            "id": _property("integer", format="int64"),
            "postulacion_id": _property("integer", format="int64"),
            "practicante_id": _property("integer", format="int64"),
            "estado": _property("string", enum=["EN_CURSO", "FINALIZADA"]),
        },
        "additionalProperties": False,
    },
    "Deliverable": {
        "type": "object",
        "required": ["id", "practica_id", "archivo", "fecha_subida", "archivo_url"],
        "properties": {
            "id": _property("integer", format="int64"),
            "practica_id": _property("integer", format="int64"),
            "archivo": _property("string"),
            "fecha_subida": _property("string", format="date-time", nullable=True),
            "archivo_url": _property("string", format="uri-reference", nullable=True),
        },
        "additionalProperties": False,
    },
    "Evaluation": {
        "type": "object",
        "required": ["id", "practica_id", "puntaje", "fecha_evaluacion", "aprobada"],
        "properties": {
            "id": _property("integer", format="int64"),
            "practica_id": _property("integer", format="int64"),
            "puntaje": _property("number", format="float"),
            "fecha_evaluacion": _property("string", format="date-time", nullable=True),
            "aprobada": _property("boolean"),
        },
        "additionalProperties": False,
    },
    "Certificate": {
        "type": "object",
        "required": ["id", "practica_id", "codigo_qr", "documento"],
        "properties": {
            "id": _property("integer", format="int64"),
            "practica_id": _property("integer", format="int64"),
            "codigo_qr": {
                "type": "object",
                "nullable": True,
                "required": ["valor", "url_verificacion", "imagen_url"],
                "properties": {
                    "valor": _property("string"),
                    "url_verificacion": _property("string", format="uri-reference"),
                    "imagen_url": _property("string", format="uri-reference"),
                },
            },
            "documento": {
                "type": "object",
                "nullable": True,
                "required": ["url"],
                "properties": {"url": _property("string", format="uri-reference")},
            },
        },
        "additionalProperties": False,
    },
    "Notification": {
        "type": "object",
        "required": [
            "id", "usuario_destino_id", "tipo", "mensaje", "metadata", "leida", "created_at",
        ],
        "properties": {
            "id": _property("integer", format="int64"),
            "usuario_destino_id": _property("integer", format="int64"),
            "tipo": _property("string"),
            "mensaje": _property("string"),
            "metadata": _property("object", additionalProperties=True),
            "leida": _property("boolean"),
            "created_at": _property("string", format="date-time", nullable=True),
        },
        "additionalProperties": False,
    },
    "RegisterRequest": {
        "type": "object",
        "required": ["email", "password", "password_confirmation", "tipo"],
        "properties": {
            "email": _property("string", format="email"),
            "password": _property(
                "string",
                format="password",
                minLength=8,
                maxLength=128,
                description="Entre 8 y 128 caracteres; debe incluir minúscula, mayúscula y número.",
            ),
            "password_confirmation": _property(
                "string",
                format="password",
                minLength=8,
                maxLength=128,
            ),
            "tipo": _property("string", enum=["practicante", "empresa"]),
        },
        "additionalProperties": False,
    },
    "LoginRequest": {
        "type": "object",
        "required": ["email", "password"],
        "properties": {
            "email": _property("string", format="email"),
            "password": _property("string", format="password"),
        },
        "additionalProperties": False,
    },
    "TokenRequest": {
        "type": "object",
        "required": ["token"],
        "properties": {"token": _property("string")},
        "additionalProperties": False,
    },
    "EmailRequest": {
        "type": "object",
        "required": ["email"],
        "properties": {"email": _property("string", format="email")},
        "additionalProperties": False,
    },
    "ResetPasswordRequest": {
        "type": "object",
        "required": ["token", "new_password"],
        "properties": {
            "token": _property("string"),
            "new_password": _property(
                "string",
                format="password",
                minLength=8,
                maxLength=128,
                description="Entre 8 y 128 caracteres; debe incluir minúscula, mayúscula y número.",
            ),
        },
        "additionalProperties": False,
    },
    "StatusResponse": {
        "type": "object",
        "required": ["status"],
        "properties": {
            "status": _property("string", enum=["ok"]),
            "message": _property("string"),
            "activation_token": _property("string"),
            "password_reset_token": _property("string"),
        },
        "additionalProperties": False,
    },
    "CsrfToken": {
        "type": "object",
        "required": ["csrf_token"],
        "properties": {"csrf_token": _property("string")},
        "additionalProperties": False,
    },
    "DeletedJobPosting": {
        "type": "object",
        "required": ["id", "mensaje"],
        "properties": {
            "id": _property("integer", format="int64"),
            "mensaje": _property("string"),
        },
        "additionalProperties": False,
    },
    "SkillRequest": {
        "type": "object",
        "required": ["habilidad"],
        "properties": {"habilidad": _property("string", minLength=1)},
        "additionalProperties": False,
    },
    "EducationRequest": {
        "type": "object",
        "required": ["formacion"],
        "properties": {"formacion": _property("string", minLength=1)},
        "additionalProperties": False,
    },
    "IdentityRequest": {
        "type": "object",
        "anyOf": [
            {"required": ["dni"]},
            {"required": ["carnet_universitario"]},
        ],
        "properties": {
            "dni": _property("string", pattern="^[0-9]{8}$"),
            "carnet_universitario": _property("string", minLength=4),
        },
        "additionalProperties": False,
    },
    "Reputation": {
        "type": "object",
        "required": ["score_reputacion"],
        "properties": {"score_reputacion": _property("number", format="float")},
        "additionalProperties": False,
    },
    "InternshipStartRequest": {
        "type": "object",
        "required": ["postulacion_id"],
        "properties": {"postulacion_id": _property("integer", format="int64")},
        "additionalProperties": False,
    },
    "EvaluationRequest": {
        "type": "object",
        "required": ["puntaje"],
        "properties": {"puntaje": _property("number", format="float", minimum=0, maximum=100)},
        "additionalProperties": False,
    },
    "DeliverableRequest": {
        "type": "object",
        "required": ["archivo"],
        "properties": {"archivo": _property("string", minLength=1)},
        "additionalProperties": False,
    },
    "CertificateVerification": {
        "type": "object",
        "required": ["codigo_qr_valor", "valido"],
        "properties": {
            "codigo_qr_valor": _property("string"),
            "valido": _property("boolean"),
        },
        "additionalProperties": False,
    },
    "UnreadCount": {
        "type": "object",
        "required": ["cantidad"],
        "properties": {"cantidad": _property("integer", minimum=0)},
        "additionalProperties": False,
    },
    "MessageResponse": {
        "type": "object",
        "required": ["mensaje"],
        "properties": {"mensaje": _property("string")},
        "additionalProperties": False,
    },
    "Health": {
        "type": "object",
        "required": ["status", "service"],
        "properties": {
            "status": _property("string", enum=["ok"]),
            "service": _property("string", enum=["ChambeaYa"]),
        },
        "additionalProperties": False,
    },
}


TAGS = {
    "auth": ("Identidad", "Registro, activación y autenticación de usuarios."),
    "certificado": ("Certificación", "Emisión, descarga y verificación de certificados."),
    "convocatoria": ("Recruitment", "Búsqueda y administración de convocatorias."),
    "postulacion": ("Recruitment", "Postulación y selección de candidatos."),
    "perfil": ("Profiles", "Perfiles de practicantes y empresas."),
    "matching": ("Matching", "Compatibilidad entre perfiles y convocatorias."),
    "practica": ("Internships", "Seguimiento de prácticas, entregables y evaluaciones."),
    "notificacion": ("Notifications", "Consulta y gestión de notificaciones."),
    "health": ("System", "Estado de disponibilidad de la API."),
}
TAG_DESCRIPTIONS = {
    "Identidad": "Registro, activación y autenticación de usuarios.",
    "Certificación": "Emisión, descarga y verificación de certificados.",
    "Recruitment": "Convocatorias y postulaciones de empresas y candidatos.",
    "Profiles": "Perfiles de practicantes y empresas.",
    "Matching": "Compatibilidad entre perfiles y convocatorias.",
    "Internships": "Seguimiento de prácticas, entregables y evaluaciones.",
    "Notifications": "Consulta y gestión de notificaciones.",
    "System": "Estado de disponibilidad de la API.",
}


def _contract(summary, response, *, description, status=200, request_body=None,
              protected=False, optional_auth=False, errors=()):
    return {
        "summary": summary,
        "description": description,
        "response": response,
        "status": status,
        "request_body": request_body,
        "protected": protected,
        "optional_auth": optional_auth,
        "errors": errors,
    }


OPERATIONS = {
    "auth.csrf_token": _contract("Obtener token CSRF", "CsrfToken",
        description="Devuelve un token CSRF que debe enviarse en X-CSRFToken para cada solicitud que modifique datos.", errors=()),
    "auth.register": _contract("Registrar usuario", "User", status=201,
        request_body="RegisterRequest", description="Crea una cuenta pendiente de activación.", errors=(400, 409, 503)),
    "auth.login": _contract("Iniciar sesión", "AuthenticatedUser", request_body="LoginRequest",
        description="Valida las credenciales y devuelve un JWT de acceso.", errors=(400, 401, 403)),
    "auth.activate": _contract("Activar cuenta", "User", request_body="TokenRequest",
        description="Activa una cuenta mediante su token de activación.", errors=(400,)),
    "auth.recover_password": _contract("Solicitar recuperación de contraseña", "StatusResponse",
        request_body="EmailRequest", description="Inicia el flujo de recuperación sin revelar si el correo existe.", errors=(400, 503)),
    "auth.resend_activation": _contract("Reenviar activación", "StatusResponse",
        request_body="EmailRequest", description="Solicita un nuevo enlace de activación.", errors=(400, 503)),
    "auth.reset_password": _contract("Restablecer contraseña", "User", request_body="ResetPasswordRequest",
        description="Cambia la contraseña usando un token vigente.", errors=(400,)),
    "auth.logout": _contract("Cerrar sesión", "StatusResponse",
        description="Confirma el cierre de sesión; el cliente descarta el JWT.", errors=()),
    "auth.me": _contract("Consultar usuario autenticado", "User", description="Devuelve la identidad del JWT.",
        protected=True, errors=(401, 404)),
    "health.health_check": _contract("Consultar estado de la API", "Health",
        description="Devuelve el estado del servicio.", errors=()),
    "convocatoria.list_job_postings": _contract("Buscar convocatorias", "JobPosting[]",
        description="Lista convocatorias publicadas y permite filtrar por texto o habilidad.",
        errors=(400,)),
    "convocatoria.list_my_job_postings": _contract("Listar mis convocatorias", "JobPosting[]",
        description="Lista las convocatorias administradas por la empresa autenticada.", protected=True,
        errors=(401, 403)),
    "convocatoria.get_job_posting": _contract("Consultar convocatoria", "JobPosting",
        description="Devuelve el detalle; un Bearer opcional permite consultar borradores propios.",
        optional_auth=True, errors=(400, 401, 403, 404)),
    "convocatoria.create_job_posting": _contract("Crear convocatoria", "JobPosting", status=201,
        request_body="JobPostingInput", description="Crea un borrador para la empresa autenticada.",
        protected=True, errors=(400, 401, 403, 409)),
    "convocatoria.publish_job_posting": _contract("Publicar convocatoria", "JobPosting",
        description="Publica una convocatoria propia.", protected=True, errors=(400, 401, 403, 404, 409)),
    "convocatoria.update_job_posting": _contract("Actualizar convocatoria", "JobPosting",
        request_body="JobPostingUpdateRequest", description="Actualiza una convocatoria propia.",
        protected=True, errors=(400, 401, 403, 404, 409)),
    "convocatoria.close_job_posting": _contract("Cerrar convocatoria", "JobPosting",
        description="Cierra una convocatoria propia.", protected=True, errors=(401, 403, 404, 409)),
    "convocatoria.reopen_job_posting": _contract("Reabrir convocatoria", "JobPosting",
        description="Reabre una convocatoria propia.", protected=True, errors=(401, 403, 404, 409)),
    "convocatoria.duplicate_job_posting": _contract("Duplicar convocatoria", "JobPosting", status=201,
        description="Crea un borrador a partir de una convocatoria propia.", protected=True,
        errors=(401, 403, 404, 409)),
    "convocatoria.delete_job_posting": _contract("Eliminar convocatoria", "DeletedJobPosting",
        description="Elimina una convocatoria propia.", protected=True, errors=(401, 403, 404, 409)),
    "postulacion.apply_to_job_posting": _contract("Postular a convocatoria", "JobApplication", status=201,
        description="Registra la postulación del practicante autenticado.", protected=True,
        errors=(401, 403, 404, 409)),
    "postulacion.list_my_job_applications": _contract("Listar mis postulaciones", "MyJobApplication[]",
        description="Lista las postulaciones del practicante autenticado.", protected=True, errors=(401, 403)),
    "postulacion.list_job_posting_applications": _contract("Listar candidatos", "CandidateApplication[]",
        description="Lista candidatos de una convocatoria administrada por la empresa.",
        protected=True, errors=(401, 403, 404)),
    "postulacion.select_job_application": _contract("Seleccionar candidato", "JobApplication",
        description="Selecciona un candidato para una convocatoria propia.", protected=True,
        errors=(401, 403, 404, 409)),
    "postulacion.reject_job_application": _contract("Rechazar postulación", "JobApplication",
        description="Rechaza una postulación de una convocatoria propia.", protected=True,
        errors=(401, 403, 404, 409)),
    "postulacion.cancel_job_application": _contract("Cancelar postulación", "JobApplication",
        description="Cancela una postulación del usuario autenticado.", protected=True,
        errors=(401, 403, 404, 409)),
    "postulacion.reconsider_job_application": _contract("Reconsiderar postulación", "JobApplication",
        description="Reconsidera una postulación de una convocatoria propia.", protected=True,
        errors=(401, 403, 404, 409)),
    "perfil.get_my_profile": _contract("Consultar mi perfil", "Profile", description="Devuelve el perfil según el tipo de usuario.",
        protected=True, errors=(401, 403, 404)),
    "perfil.update_my_profile": _contract("Actualizar perfil de practicante", "InternProfile",
        request_body="InternProfileInput", description="Actualiza los datos del practicante autenticado.",
        protected=True, errors=(400, 401, 403, 404)),
    "perfil.update_my_company": _contract("Actualizar perfil de empresa", "CompanyProfile",
        request_body="CompanyProfileInput", description="Actualiza los datos de la empresa autenticada.",
        protected=True, errors=(400, 401, 403, 404, 409)),
    "perfil.add_my_skill": _contract("Agregar habilidad", "InternProfile", request_body="SkillRequest",
        description="Agrega una habilidad al perfil del practicante autenticado.", protected=True,
        errors=(400, 401, 403, 404, 409)),
    "perfil.add_my_education": _contract("Agregar formación", "InternProfile", request_body="EducationRequest",
        description="Agrega formación educativa al perfil del practicante.", protected=True,
        errors=(400, 401, 403, 404, 409)),
    "perfil.verify_my_identity": _contract("Verificar identidad", "InternProfile", request_body="IdentityRequest",
        description="Registra DNI y carnet universitario para verificar la identidad.", protected=True,
        errors=(400, 401, 403, 404, 409)),
    "perfil.get_my_reputation": _contract("Consultar reputación", "Reputation",
        description="Devuelve el puntaje de reputación del practicante autenticado.", protected=True,
        errors=(401,)),
    "matching.suggest_job_postings": _contract("Consultar convocatorias compatibles", "Match[]",
        description="Lista coincidencias calculadas para el practicante autenticado.", protected=True,
        errors=(401, 403)),
    "matching.calculate_match": _contract("Calcular compatibilidad", "Match[]",
        description="Calcula y guarda coincidencias para el practicante autenticado.", protected=True,
        errors=(401, 403)),
    "notificacion.list_notifications": _contract("Listar notificaciones", "Notification[]",
        description="Lista las notificaciones del usuario autenticado.", protected=True, errors=(401,)),
    "notificacion.count_unread": _contract("Contar notificaciones no leídas", "UnreadCount",
        description="Devuelve la cantidad de notificaciones sin leer.", protected=True, errors=(401,)),
    "notificacion.mark_as_read": _contract("Marcar notificación como leída", "MessageResponse",
        description="Marca como leída una notificación del usuario autenticado.", protected=True,
        errors=(401, 404)),
    "notificacion.mark_all_as_read": _contract("Marcar todas como leídas", "MessageResponse",
        description="Marca como leídas todas las notificaciones del usuario autenticado.", protected=True,
        errors=(401,)),
    "practica.start_internship": _contract("Iniciar práctica", "Internship", status=201,
        request_body="InternshipStartRequest", description="Inicia la práctica de una postulación seleccionada.",
        protected=True, errors=(400, 401, 403, 404, 409)),
    "practica.list_internships": _contract("Listar mis prácticas", "Internship[]",
        description="Lista las prácticas visibles para el usuario autenticado.", protected=True, errors=(401, 404)),
    "practica.get_internship": _contract("Consultar práctica", "Internship",
        description="Devuelve una práctica accesible para el usuario autenticado.", protected=True,
        errors=(401, 403, 404)),
    "practica.register_evaluation": _contract("Registrar evaluación", "Internship", status=201,
        request_body="EvaluationRequest", description="Registra una evaluación de la práctica.",
        protected=True, errors=(400, 401, 403, 404, 409)),
    "practica.upload_deliverable": _contract("Subir entregable", "Internship", status=201,
        request_body="DeliverableUpload", description="Carga un archivo permitido o registra su nombre.",
        protected=True, errors=(400, 401, 403, 404, 409, 413, 415)),
    "practica.get_deliverables_history": _contract("Consultar entregables", "Deliverable[]",
        description="Lista los entregables de una práctica accesible.", protected=True,
        errors=(401, 403, 404)),
    "practica.get_evaluations_history": _contract("Consultar evaluaciones", "Evaluation[]",
        description="Lista las evaluaciones de una práctica accesible.", protected=True,
        errors=(401, 403, 404)),
    "practica.delete_deliverable": _contract("Eliminar entregable", "Deliverable",
        description="Elimina un entregable de una práctica accesible.", protected=True,
        errors=(401, 403, 404, 409)),
    "practica.delete_evaluation": _contract("Eliminar evaluación", "Evaluation",
        description="Elimina una evaluación de una práctica accesible.", protected=True,
        errors=(401, 403, 404, 409)),
    "practica.download_deliverable": _contract("Descargar entregable", "BinaryFile",
        description="Descarga un archivo de entregable.", protected=True, errors=(401, 403, 404)),
    "practica.finish_internship": _contract("Finalizar práctica", "Internship",
        description="Finaliza una práctica accesible para el usuario autenticado.", protected=True,
        errors=(401, 403, 404, 409)),
    "certificado.issue_certificate_route": _contract("Emitir certificado", "Certificate", status=(200, 201),
        description="Emite un certificado para una práctica completada; una emisión repetida devuelve el existente.",
        protected=True, errors=(401, 403, 404, 409)),
    "certificado.verify_certificate_route": _contract("Verificar certificado", "CertificateVerification",
        description="Comprueba la validez del código QR de un certificado.", errors=(404,)),
    "certificado.get_certificate_by_internship": _contract("Consultar certificado de práctica", "Certificate",
        description="Devuelve el certificado de una práctica propia.", protected=True,
        errors=(401, 403, 404)),
    "certificado.download_certificate_pdf": _contract("Descargar certificado PDF", "PdfFile",
        description="Descarga el certificado PDF de una práctica propia.", protected=True,
        errors=(401, 403, 404, 409)),
    "certificado.download_certificate_qr": _contract("Descargar QR del certificado", "PngFile",
        description="Descarga la imagen QR de un certificado.", errors=(404,)),
}


def _openapi_path(rule):
    return PATH_PARAMETER.sub(r"{\2}", rule)


def _parameter_type(converter):
    converter_name = type(converter).__name__.lower()
    if "integer" in converter_name:
        return {"type": "integer", "format": "int64"}
    if "float" in converter_name:
        return {"type": "number", "format": "float"}
    if "uuid" in converter_name:
        return {"type": "string", "format": "uuid"}
    return {"type": "string"}


def _json_content(schema):
    if schema.endswith("[]"):
        item_schema = schema[:-2]
        if item_schema == "Profile":
            return {"schema": {"oneOf": [_ref("InternProfile"), _ref("CompanyProfile")]}}
        return {"schema": {"type": "array", "items": _ref(item_schema)}}
    if schema == "Profile":
        return {"schema": {"oneOf": [_ref("InternProfile"), _ref("CompanyProfile")]}}
    return {"schema": _ref(schema)}


def _response(description, schema=None, media_type="application/json"):
    response = {"description": description}
    if schema:
        response["content"] = {media_type: _json_content(schema)}
    return response


def _request_body(schema_name):
    if schema_name == "DeliverableUpload":
        return {
            "required": True,
            "content": {
                "multipart/form-data": {
                    "schema": {
                        "type": "object",
                        "required": ["archivo"],
                        "properties": {
                            "archivo": {
                                "type": "string",
                                "format": "binary",
                                "description": "Archivo PDF, DOC, DOCX o ZIP de hasta 10 MB.",
                            }
                        },
                    }
                },
                "application/json": {"schema": _ref("DeliverableRequest")},
            },
        }
    return {
        "required": True,
        "content": {"application/json": {"schema": _ref(schema_name)}},
    }


def _success_response(contract, status):
    response_schema = contract["response"]
    descriptions = {
        "201": "Recurso creado.",
        "200": "Operación completada correctamente.",
    }
    if response_schema in {"BinaryFile", "PdfFile", "PngFile"}:
        media_type = {
            "BinaryFile": "application/octet-stream",
            "PdfFile": "application/pdf",
            "PngFile": "image/png",
        }[response_schema]
        return _response(descriptions[status], "Binary", media_type)
    return _response(descriptions[status], response_schema)


def _error_description(status):
    return {
        400: "Los datos enviados no son válidos o la regla de negocio no se cumple.",
        401: "Falta un JWT válido en Authorization: Bearer.",
        403: "El usuario autenticado no tiene permiso para este recurso.",
        404: "El recurso solicitado no existe o no está disponible.",
        409: "La operación entra en conflicto con el estado o datos existentes.",
        413: "El archivo supera el tamaño máximo permitido.",
        415: "El tipo de contenido no está soportado.",
        500: "Ocurrió un error interno al procesar la operación.",
        503: "El servicio de correo no está disponible.",
    }[status]


def _operation_contract(endpoint, method):
    contract = OPERATIONS.get(endpoint)
    if contract is None:
        raise RuntimeError(f"Falta contrato OpenAPI para {method.upper()} {endpoint}")
    return contract


def build_openapi_document(app, server_url):
    """Build the explicit OpenAPI contract from registered REST routes."""
    paths = {}
    for rule in app.url_map.iter_rules():
        blueprint_name = rule.endpoint.split(".", 1)[0]
        if blueprint_name not in API_BLUEPRINTS:
            continue

        path = _openapi_path(rule.rule)
        path_item = paths.setdefault(path, {})
        parameters = [
            {
                "name": argument,
                "in": "path",
                "required": True,
                "schema": _parameter_type(rule._converters[argument]),
            }
            for argument in sorted(rule.arguments)
        ]
        methods = {method.lower() for method in (rule.methods or ())}
        for method in sorted(HTTP_METHODS.intersection(methods)):
            contract = _operation_contract(rule.endpoint, method)
            tag, _tag_description = TAGS[blueprint_name]
            operation = {
                "operationId": f"{blueprint_name}_{rule.endpoint.split('.', 1)[1]}_{method}",
                "tags": [tag],
                "summary": contract["summary"],
                "description": contract["description"],
                "responses": {
                    str(status): _success_response(contract, str(status))
                    for status in (
                        contract["status"]
                        if isinstance(contract["status"], (tuple, list))
                        else (contract["status"],)
                    )
                },
            }
            if parameters:
                operation["parameters"] = parameters
            if rule.endpoint == "convocatoria.list_job_postings" and method == "get":
                operation["parameters"] = [
                    {
                        "name": "q",
                        "in": "query",
                        "required": False,
                        "schema": {"type": "string"},
                        "description": "Texto para buscar convocatorias publicadas.",
                    },
                    {
                        "name": "habilidad",
                        "in": "query",
                        "required": False,
                        "schema": {"type": "string"},
                        "description": (
                            "Habilidad requerida (sin distinguir mayúsculas) "
                            "para filtrar convocatorias publicadas."
                        ),
                    },
                ]
            if contract["request_body"]:
                operation["requestBody"] = _request_body(contract["request_body"])
            if method in {"post", "put", "patch", "delete"}:
                operation["responses"].setdefault(
                    "400",
                    _response("El token CSRF falta o no es válido.", "Error"),
                )
            security = []
            if contract["protected"]:
                security.append({"bearerAuth": []})
            elif contract["optional_auth"]:
                security.extend(({"bearerAuth": []}, {}))
            if method in {"post", "put", "patch", "delete"}:
                for requirement in security:
                    requirement["csrfToken"] = []
                if not security:
                    security.append({"csrfToken": []})
            if security:
                operation["security"] = security
            for error_status in contract["errors"]:
                error_schema = _response(
                    _error_description(error_status),
                    "Error",
                )
                if contract["response"] in {"BinaryFile", "PdfFile", "PngFile"}:
                    error_schema["content"] = {"application/json": {"schema": _ref("Error")}}
                operation["responses"][str(error_status)] = error_schema
            operation["responses"]["500"] = _response(
                _error_description(500), "Error"
            )
            path_item[method] = operation

    tags = [
        {"name": name, "description": description}
        for name, description in TAG_DESCRIPTIONS.items()
    ]
    schemas = {
        **SCHEMAS,
        "Profile": {"oneOf": [_ref("InternProfile"), _ref("CompanyProfile")]},
        "Binary": {"type": "string", "format": "binary"},
    }
    return {
        "openapi": "3.0.3",
        "info": {
            "title": "ChambeaYa REST API",
            "version": "1.0.0",
            "description": (
                "Contrato REST de ChambeaYa. Los endpoints protegidos requieren "
                "el JWT devuelto por /auth/login en Authorization: Bearer."
            ),
        },
        "servers": [{"url": server_url}],
        "tags": tags,
        "paths": paths,
        "components": {
            "securitySchemes": {
                "bearerAuth": {
                    "type": "http",
                    "scheme": "bearer",
                    "bearerFormat": "JWT",
                    "description": "Pega el access_token obtenido en /auth/login.",
                },
                "csrfToken": {
                    "type": "apiKey",
                    "in": "header",
                    "name": "X-CSRFToken",
                    "description": "Obtener mediante GET /auth/csrf-token. La cookie de sesión debe conservarse.",
                },
            },
            "schemas": schemas,
        },
    }


def openapi_json():
    from flask import current_app

    return jsonify(build_openapi_document(current_app, request.host_url.rstrip("/")))
