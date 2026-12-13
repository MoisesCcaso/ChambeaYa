"""OpenAPI and Swagger UI contracts (Dado / Cuando / Entonces)."""

from bootstrap.openapi import API_BLUEPRINTS, build_openapi_document


def test_dado_el_mapa_de_rutas_cuando_se_genera_openapi_entonces_cada_operacion_tiene_contrato(app):
    document = build_openapi_document(app, "http://localhost")
    operations = [
        operation
        for path_item in document["paths"].values()
        for operation in path_item.values()
    ]

    assert document["openapi"] == "3.0.3"
    assert operations
    assert all(operation.get("tags") for operation in operations)
    assert all(operation.get("summary") for operation in operations)
    assert all(operation.get("responses") for operation in operations)
    assert all(
        any("content" in response for response in operation["responses"].values())
        for operation in operations
    )


def test_dado_el_contrato_cuando_se_consulta_autenticacion_entonces_declara_bearer_jwt(app):
    document = build_openapi_document(app, "http://localhost")
    components = document["components"]
    login = document["paths"]["/auth/login"]["post"]
    csrf_token = document["paths"]["/auth/csrf-token"]["get"]
    profile = document["paths"]["/perfil/me"]["get"]
    update_profile = document["paths"]["/perfil/me"]["put"]
    public_search = document["paths"]["/convocatorias"]["get"]
    optional_detail = document["paths"]["/convocatorias/{job_posting_id}"]["get"]

    assert components["securitySchemes"]["bearerAuth"] == {
        "type": "http",
        "scheme": "bearer",
        "bearerFormat": "JWT",
        "description": "Pega el access_token obtenido en /auth/login.",
    }
    assert components["securitySchemes"]["csrfToken"]["name"] == "X-CSRFToken"
    assert csrf_token["responses"]["200"]["content"]["application/json"]["schema"]["$ref"] == (
        "#/components/schemas/CsrfToken"
    )
    assert login["security"] == [{"csrfToken": []}]
    assert login["requestBody"]["content"]["application/json"]["schema"]["$ref"] == (
        "#/components/schemas/LoginRequest"
    )
    assert profile["security"] == [{"bearerAuth": []}]
    assert update_profile["security"] == [
        {"bearerAuth": [], "csrfToken": []}
    ]
    assert "401" in profile["responses"]
    assert "security" not in public_search
    assert optional_detail["security"] == [{"bearerAuth": []}, {}]


def test_dado_el_contrato_cuando_se_consultan_descargas_entonces_documenta_archivos_y_respuestas(app):
    document = build_openapi_document(app, "http://localhost")
    pdf = document["paths"]["/certificados/practica/{internship_id}/pdf"]["get"]
    deliverable = document[
        "paths"
    ]["/practicas/{internship_id}/entregables/{deliverable_id}/archivo"]["get"]
    upload = document["paths"]["/practicas/{internship_id}/entregables"]["post"]

    assert "application/pdf" in pdf["responses"]["200"]["content"]
    assert "application/octet-stream" in deliverable["responses"]["200"]["content"]
    assert "multipart/form-data" in upload["requestBody"]["content"]
    assert "application/json" in upload["requestBody"]["content"]


def test_dado_la_api_cuando_se_sirve_openapi_y_swagger_entonces_zap_y_la_ui_siguen_disponibles(client):
    spec_response = client.get("/openapi.json")
    ui_response = client.get("/docs/")

    assert spec_response.status_code == 200
    assert spec_response.get_json()["openapi"] == "3.0.3"
    assert ui_response.status_code == 200
    assert b"swagger-ui" in ui_response.data.lower()


def test_dado_el_mapa_flask_cuando_se_filtran_blueprints_entonces_solo_se_incluye_la_api(app):
    document = build_openapi_document(app, "http://localhost")
    expected_operation_ids = {
        f"{rule.endpoint.split('.', 1)[0]}_{rule.endpoint.split('.', 1)[1]}_{method.lower()}"
        for rule in app.url_map.iter_rules()
        if rule.endpoint.split(".", 1)[0] in API_BLUEPRINTS
        for method in (rule.methods or ())
        if method.lower() in {"get", "post", "put", "patch", "delete"}
    }
    documented_operation_ids = {
        operation["operationId"]
        for path_item in document["paths"].values()
        for operation in path_item.values()
    }

    assert documented_operation_ids == expected_operation_ids


def test_dado_el_contrato_cuando_se_revisan_errores_y_validaciones_entonces_coinciden_con_la_api(app):
    document = build_openapi_document(app, "http://localhost")
    paths = document["paths"]
    schemas = document["components"]["schemas"]

    assert "403" in paths["/auth/login"]["post"]["responses"]
    assert "404" not in paths["/auth/activate"]["post"]["responses"]
    assert "404" not in paths["/auth/reset-password"]["post"]["responses"]
    assert "403" in paths["/perfil/me"]["get"]["responses"]
    assert "403" in paths["/perfil/me"]["put"]["responses"]
    assert "404" not in paths["/perfil/me/reputacion"]["get"]["responses"]
    assert "403" in paths["/postulaciones/me"]["get"]["responses"]
    assert "403" in paths["/matching/sugerencias"]["get"]["responses"]
    assert "404" not in paths["/matching/sugerencias"]["get"]["responses"]
    assert "404" in paths["/practicas"]["get"]["responses"]

    assert schemas["RegisterRequest"]["properties"]["password"]["maxLength"] == 128
    assert schemas["ResetPasswordRequest"]["properties"]["new_password"]["maxLength"] == 128
    assert schemas["IdentityRequest"]["properties"]["carnet_universitario"]["minLength"] == 4
    assert schemas["InternProfileInput"]["properties"]["dni"]["pattern"] == "^[0-9]{8}$"
    assert schemas["JobPosting"]["properties"]["descripcion"]["nullable"] is True
    assert schemas["JobPostingInput"]["required"] == ["titulo"]


def test_dado_busqueda_publica_cuando_se_revisa_openapi_entonces_declara_q_y_habilidad(app):
    document = build_openapi_document(app, "http://localhost")
    parameters = document["paths"]["/convocatorias"]["get"]["parameters"]

    assert [param["name"] for param in parameters] == ["q", "habilidad"]
    assert all(param["in"] == "query" and param["required"] is False for param in parameters)

