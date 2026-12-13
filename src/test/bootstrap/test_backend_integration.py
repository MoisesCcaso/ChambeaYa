import io
import tempfile
import unittest
from unittest.mock import patch

from flask.testing import FlaskClient
from bootstrap.app import create_app
from shared.database import db
from identity.infrastructure.smtp_auth_email_sender import SmtpAuthEmailSender
from identity.infrastructure.sqlalchemy_user_repository import SqlAlchemyUserRepository


class AuthenticatedTestClient(FlaskClient):
    """Carries the JWT returned by login through integration-test requests."""

    access_token = None

    def open(self, *args, **kwargs):
        headers = kwargs.setdefault("headers", {})
        method = kwargs.get("method", "GET").upper()
        if method in {"POST", "PUT", "PATCH", "DELETE"} and "X-CSRFToken" not in headers:
            csrf_response = super().open("/auth/csrf-token", method="GET")
            headers["X-CSRFToken"] = csrf_response.get_json()["csrf_token"]
        if self.access_token:
            headers.setdefault("Authorization", f"Bearer {self.access_token}")
        response = super().open(*args, **kwargs)
        path = response.request.path
        if path == "/auth/login" and response.status_code == 200:
            self.access_token = response.get_json().get("access_token")
        elif path == "/auth/logout" and response.status_code == 200:
            self.access_token = None
        return response


class BackendIntegrationTest(unittest.TestCase):
    def setUp(self):
        self.uploads = tempfile.TemporaryDirectory()
        self.app = create_app("testing")
        self.app.config.update(
            SECRET_KEY="testing-secret-key-of-at-least-32-bytes",
            UPLOAD_FOLDER=self.uploads.name,
        )
        self.app.test_client_class = AuthenticatedTestClient
        with self.app.app_context():
            db.create_all()
        self.company = self.app.test_client()
        self.intern = self.app.test_client()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
        self.uploads.cleanup()

    def request(self, client, method, path, expected, **kwargs):
        response = getattr(client, method)(path, **kwargs)
        self.assertEqual(
            expected,
            response.status_code,
            response.get_json(silent=True),
        )
        return response

    def register_activate_login(self, client, email, password, role):
        registered = self.request(
            client,
            "post",
            "/auth/register",
            201,
            json={
                "email": email,
                "password": password,
                "password_confirmation": password,
                "tipo": role,
            },
        ).get_json()
        self.request(
            client,
            "post",
            "/auth/activate",
            200,
            json={"token": registered["activation_token"]},
        )
        login_response = self.request(
            client,
            "post",
            "/auth/login",
            200,
            json={"email": email, "password": password},
        )
        self.assertTrue(login_response.get_json().get("access_token"))
        self.assertEqual(
            registered["id"],
            self.request(client, "get", "/auth/me", 200).get_json()["id"],
        )
        return registered

    def prepare_users_and_job_posting(self):
        self.register_activate_login(
            self.company,
            "empresa@example.com",
            "Empresa123",
            "empresa",
        )
        self.request(
            self.company,
            "put",
            "/perfil/me/empresa",
            200,
            json={"razon_social": "Tech SAC", "ruc": "20131312955"},
        )
        job_posting = self.request(
            self.company,
            "post",
            "/convocatorias",
            201,
            json={
                "titulo": "Backend Python",
                "descripcion": "Desarrollo de APIs Flask",
                "habilidades_requeridas": ["Python", "Flask"],
                "beneficios": ["Mentoría"],
            },
        ).get_json()
        self.request(
            self.company,
            "post",
            f"/convocatorias/{job_posting['id']}/publicar",
            200,
        )

        self.register_activate_login(
            self.intern,
            "practicante@example.com",
            "Student123",
            "practicante",
        )
        self.request(
            self.intern,
            "put",
            "/perfil/me",
            200,
            json={
                "nombres": "Ana",
                "apellidos": "Torres",
                "habilidades": ["python", "FLASK"],
                "formacion_educativa": ["UNSA"],
            },
        )
        return job_posting

    def test_complete_business_flow(self):
        job_posting = self.prepare_users_and_job_posting()
        job_posting_id = job_posting["id"]

        matches = self.request(
            self.intern, "get", "/matching/sugerencias", 200
        ).get_json()
        self.assertEqual(100.0, matches[0]["score_compatibilidad"])

        job_application = self.request(
            self.intern,
            "post",
            f"/postulaciones/convocatorias/{job_posting_id}",
            201,
        ).get_json()
        self.request(
            self.intern,
            "post",
            f"/postulaciones/convocatorias/{job_posting_id}",
            409,
        )
        self.request(
            self.company,
            "post",
            f"/postulaciones/{job_application['id']}/seleccionar",
            200,
        )

        internship = self.request(
            self.company,
            "post",
            "/practicas",
            201,
            json={"postulacion_id": job_application["id"]},
        ).get_json()
        internship_id = internship["id"]

        self.request(
            self.intern,
            "post",
            f"/practicas/{internship_id}/entregables",
            201,
            data={"archivo": (io.BytesIO(b"%PDF test"), "informe.pdf")},
            content_type="multipart/form-data",
        )
        deliverables = self.request(
            self.intern,
            "get",
            f"/practicas/{internship_id}/entregables",
            200,
        ).get_json()
        file_name = self.request(
            self.intern,
            "get",
            deliverables[0]["archivo_url"],
            200,
        )
        self.assertEqual(b"%PDF test", file_name.data)
        file_name.close()

        self.request(
            self.company,
            "post",
            f"/practicas/{internship_id}/evaluar",
            201,
            json={"puntaje": 90},
        )
        self.request(
            self.company,
            "post",
            f"/practicas/{internship_id}/finalizar",
            200,
        )

        certificate = self.request(
            self.company,
            "post",
            f"/certificados/{internship_id}/emitir",
            201,
        ).get_json()
        code = certificate["codigo_qr"]["valor"]
        queried_certificate = self.request(
            self.intern,
            "get",
            f"/certificados/practica/{internship_id}",
            200,
        ).get_json()
        self.assertEqual(certificate["id"], queried_certificate["id"])
        repeated_certificate = self.request(
            self.company,
            "post",
            f"/certificados/{internship_id}/emitir",
            200,
        ).get_json()
        self.assertEqual(certificate["id"], repeated_certificate["id"])
        verification = self.request(
            self.intern,
            "get",
            f"/certificados/verificar/{code}",
            200,
        ).get_json()
        self.assertTrue(verification["valido"])
        self.assertEqual(
            "application/pdf",
            self.request(
                self.intern,
                "get",
                certificate["documento"]["url"],
                200,
            ).mimetype,
        )
        self.assertEqual(
            "image/png",
            self.request(
                self.intern,
                "get",
                certificate["codigo_qr"]["imagen_url"],
                200,
            ).mimetype,
        )

    def test_authorization_and_business_guards(self):
        job_posting = self.prepare_users_and_job_posting()
        job_application = self.request(
            self.intern,
            "post",
            f"/postulaciones/convocatorias/{job_posting['id']}",
            201,
        ).get_json()
        self.request(
            self.company,
            "post",
            f"/postulaciones/{job_application['id']}/seleccionar",
            200,
        )
        internship = self.request(
            self.company,
            "post",
            "/practicas",
            201,
            json={"postulacion_id": job_application["id"]},
        ).get_json()

        self.request(
            self.company,
            "post",
            f"/practicas/{internship['id']}/finalizar",
            409,
        )
        notification_list = self.request(
            self.intern, "get", "/notificaciones", 200
        ).get_json()
        self.request(
            self.company,
            "put",
            f"/notificaciones/{notification_list[0]['id']}/leer",
            404,
        )
        self.request(
            self.intern,
            "put",
            f"/notificaciones/{notification_list[0]['id']}/leer",
            200,
        )

    def test_auth_validation_and_password_reset(self):
        self.request(
            self.intern,
            "post",
            "/auth/register",
            400,
            json={
                "email": "correo-invalido",
                "password": "12345678",
                "password_confirmation": "12345678",
                "tipo": "practicante",
            },
        )
        self.request(
            self.intern,
            "post",
            "/auth/register",
            400,
            json={
                "email": "debil@example.com",
                "password": "sololetras",
                "password_confirmation": "sololetras",
                "tipo": "practicante",
            },
        )
        self.request(
            self.intern,
            "post",
            "/auth/register",
            400,
            json={
                "email": "diferentes@example.com",
                "password": "Segura123",
                "password_confirmation": "Distinta123",
                "tipo": "practicante",
            },
        )
        registered = self.request(
            self.intern,
            "post",
            "/auth/register",
            201,
            json={
                "email": "reset@example.com",
                "password": "Original123",
                "password_confirmation": "Original123",
                "tipo": "practicante",
            },
        ).get_json()
        self.request(
            self.intern,
            "post",
            "/auth/activate",
            200,
            json={"token": registered["activation_token"]},
        )
        recovered = self.request(
            self.intern,
            "post",
            "/auth/recover-password",
            200,
            json={"email": "reset@example.com"},
        ).get_json()
        self.request(
            self.intern,
            "post",
            "/auth/reset-password",
            200,
            json={
                "token": recovered["password_reset_token"],
                "new_password": "NuevaClave123",
            },
        )
        self.request(
            self.intern,
            "post",
            "/auth/login",
            200,
            json={"email": "reset@example.com", "password": "NuevaClave123"},
        )

    def test_activation_token_is_emailed_and_hidden_in_normal_mode(self):
        self.app.config["EXPOSE_AUTH_TOKENS"] = False
        registered = self.request(
            self.intern,
            "post",
            "/auth/register",
            201,
            json={
                "email": "verificacion@example.com",
                "password": "Segura123",
                "password_confirmation": "Segura123",
                "tipo": "practicante",
            },
        ).get_json()
        self.assertNotIn("activation_token", registered)
        self.request(
            self.intern,
            "post",
            "/auth/login",
            403,
            json={
                "email": "verificacion@example.com",
                "password": "Segura123",
            },
        )

        with self.app.app_context():
            first_token = (
                SqlAlchemyUserRepository()
                .find_by_email("verificacion@example.com")
                .activation_token
            )
        resent = self.request(
            self.intern,
            "post",
            "/auth/resend-activation",
            200,
            json={"email": "verificacion@example.com"},
        ).get_json()
        self.assertNotIn("activation_token", resent)
        with self.app.app_context():
            second_token = (
                SqlAlchemyUserRepository()
                .find_by_email("verificacion@example.com")
                .activation_token
            )
        self.assertNotEqual(first_token, second_token)

        self.request(
            self.intern,
            "post",
            "/auth/activate",
            200,
            json={"token": second_token},
        )
        self.request(
            self.intern,
            "post",
            "/auth/login",
            200,
            json={
                "email": "verificacion@example.com",
                "password": "Segura123",
            },
        )

    def test_smtp_sender_builds_activation_email(self):
        sender = SmtpAuthEmailSender(
            delivery_mode="smtp",
            app_url="http://127.0.0.1:5000",
            server="smtp.example.com",
            port=587,
            username="mailer@example.com",
            password="smtp-secret",
            use_tls=True,
            sender="ChambeaYa <mailer@example.com>",
        )
        with patch(
            "identity.infrastructure.smtp_auth_email_sender.smtplib.SMTP"
        ) as smtp_class:
            smtp = smtp_class.return_value.__enter__.return_value
            sender.send_activation("usuario@example.com", "token-seguro")

        smtp_class.assert_called_once_with(
            "smtp.example.com",
            587,
            timeout=15,
        )
        smtp.starttls.assert_called_once()
        smtp.login.assert_called_once_with("mailer@example.com", "smtp-secret")
        message = smtp.send_message.call_args.args[0]
        self.assertEqual("usuario@example.com", message["To"])
        plain_text = next(
            part.get_content()
            for part in message.walk()
            if part.get_content_type() == "text/plain"
        )
        self.assertIn(
            "http://127.0.0.1:5000/activar?token=token-seguro",
            plain_text,
        )

        self.app.config["MAIL_DELIVERY_MODE"] = "smtp"
        runner = self.app.test_cli_runner()
        with patch.object(SmtpAuthEmailSender, "send_test") as send_test:
            result = runner.invoke(
                args=["test-email", "--to", "destino@example.com"]
            )
        self.assertEqual(0, result.exit_code, result.output)
        self.assertIn("Correo de prueba enviado", result.output)
        send_test.assert_called_once_with("destino@example.com")

    def test_demo_seed_requires_demo_password(self):
        self.app.config["DEMO_PASSWORD"] = None
        result = self.app.test_cli_runner().invoke(args=["seed-demo"])
        self.assertNotEqual(0, result.exit_code)
        self.assertIn("Define DEMO_PASSWORD", result.output)

    def test_demo_seed_is_repeatable_and_covers_main_flows(self):
        self.app.config["DEMO_PASSWORD"] = "Demo1234"

        runner = self.app.test_cli_runner()
        first_seed = runner.invoke(args=["seed-demo"])
        self.assertEqual(0, first_seed.exit_code, first_seed.output)
        second_seed = runner.invoke(args=["seed-demo"])
        self.assertEqual(0, second_seed.exit_code, second_seed.output)
        self.assertIn("no se duplicaron datos", second_seed.output)

        self.request(
            self.intern,
            "post",
            "/auth/login",
            200,
            json={
                "email": "practicante@demo.local",
                "password": "Demo1234",
            },
        )
        self.request(
            self.company,
            "post",
            "/auth/login",
            200,
            json={
                "email": "empresa@demo.local",
                "password": "Demo1234",
            },
        )

        self.assertGreaterEqual(
            len(self.request(self.intern, "get", "/convocatorias", 200).get_json()),
            3,
        )
        self.assertEqual(
            2,
            len(self.request(self.intern, "get", "/postulaciones/me", 200).get_json()),
        )
        self.assertGreaterEqual(
            len(self.request(self.intern, "get", "/matching/sugerencias", 200).get_json()),
            2,
        )
        self.assertEqual(
            1,
            len(self.request(self.intern, "get", "/practicas", 200).get_json()),
        )
        self.assertGreaterEqual(
            len(self.request(self.company, "get", "/convocatorias/mis", 200).get_json()),
            4,
        )

    def test_new_company_completes_profile_before_creating_openings(self):
        self.register_activate_login(
            self.company,
            "empresa-nueva@example.com",
            "Empresa123",
            "empresa",
        )

        missing_profile = self.request(self.company, "get", "/perfil/me", 404)
        self.assertEqual(
            "Perfil de empresa no encontrado",
            missing_profile.get_json()["error"],
        )
        self.request(
            self.company,
            "post",
            "/convocatorias",
            403,
            json={"titulo": "Convocatoria prematura"},
        )

        company = self.request(
            self.company,
            "put",
            "/perfil/me/empresa",
            200,
            json={
                "razon_social": "Empresa Nueva S.A.C.",
                "ruc": "20100070970",
            },
        ).get_json()
        self.assertTrue(company["verificada"])

        opening = self.request(
            self.company,
            "post",
            "/convocatorias",
            201,
            json={
                "titulo": "Practicante de sistemas",
                "descripcion": "Apoyo al equipo de desarrollo.",
                "habilidades_requeridas": ["Python"],
                "beneficios": ["Mentoría"],
            },
        ).get_json()
        self.assertEqual("borrador", opening["estado"])

    def test_profile_lists_and_identity_can_be_cleared(self):
        self.register_activate_login(
            self.intern,
            "perfil-editable@example.com",
            "Student123",
            "practicante",
        )
        self.request(
            self.intern,
            "put",
            "/perfil/me",
            200,
            json={
                "nombres": "Ana",
                "apellidos": "Torres",
                "dni": "12345678",
                "carnet_universitario": "20260001",
                "habilidades": ["Python", "SQL"],
                "formacion_educativa": ["UNSA"],
            },
        )
        updated = self.request(
            self.intern,
            "put",
            "/perfil/me",
            200,
            json={
                "nombres": "Ana",
                "apellidos": "Torres",
                "dni": None,
                "carnet_universitario": None,
                "habilidades": ["Python"],
                "formacion_educativa": [],
            },
        ).get_json()
        self.assertEqual(["Python"], updated["habilidades"])
        self.assertEqual([], updated["formacion_educativa"])
        self.assertIsNone(updated["dni"])
        self.assertIsNone(updated["carnet_universitario"])
        self.assertFalse(updated["identidad_verificada"])

    def test_opening_management_actions(self):
        opening = self.prepare_users_and_job_posting()
        opening_id = opening["id"]

        self.request(
            self.company,
            "delete",
            f"/convocatorias/{opening_id}",
            409,
        )
        closed = self.request(
            self.company,
            "post",
            f"/convocatorias/{opening_id}/cerrar",
            200,
        ).get_json()
        self.assertEqual("cerrada", closed["estado"])
        reopened = self.request(
            self.company,
            "post",
            f"/convocatorias/{opening_id}/reabrir",
            200,
        ).get_json()
        self.assertEqual("publicada", reopened["estado"])
        self.assertIsNone(reopened["fecha_cierre"])

        duplicate = self.request(
            self.company,
            "post",
            f"/convocatorias/{opening_id}/duplicar",
            201,
        ).get_json()
        self.assertEqual("borrador", duplicate["estado"])
        self.assertEqual("Copia de Backend Python", duplicate["titulo"])
        self.assertEqual(opening["habilidades_requeridas"], duplicate["habilidades_requeridas"])
        deleted = self.request(
            self.company,
            "delete",
            f"/convocatorias/{duplicate['id']}",
            200,
        ).get_json()
        self.assertEqual(duplicate["id"], deleted["id"])
        self.request(
            self.company,
            "get",
            f"/convocatorias/{duplicate['id']}",
            404,
        )

    def test_application_withdrawal_and_candidate_reconsideration(self):
        opening = self.prepare_users_and_job_posting()
        opening_id = opening["id"]
        first = self.request(
            self.intern,
            "post",
            f"/postulaciones/convocatorias/{opening_id}",
            201,
        ).get_json()
        cancelled = self.request(
            self.intern,
            "post",
            f"/postulaciones/{first['id']}/cancelar",
            200,
        ).get_json()
        self.assertEqual("cancelada", cancelled["estado"])
        reactivated = self.request(
            self.intern,
            "post",
            f"/postulaciones/convocatorias/{opening_id}",
            201,
        ).get_json()
        self.assertEqual(first["id"], reactivated["id"])
        self.assertEqual("pendiente", reactivated["estado"])

        second_client = self.app.test_client()
        self.register_activate_login(
            second_client,
            "segundo-practicante@example.com",
            "Student123",
            "practicante",
        )
        self.request(
            second_client,
            "put",
            "/perfil/me",
            200,
            json={
                "nombres": "Luis",
                "apellidos": "Ramos",
                "habilidades": ["Python"],
            },
        )
        second = self.request(
            second_client,
            "post",
            f"/postulaciones/convocatorias/{opening_id}",
            201,
        ).get_json()

        self.request(
            self.company,
            "post",
            f"/postulaciones/{first['id']}/seleccionar",
            200,
        )
        reconsidered = self.request(
            self.company,
            "post",
            f"/postulaciones/{second['id']}/reconsiderar",
            200,
        ).get_json()
        self.assertEqual("pendiente", reconsidered["estado"])
        self.request(
            self.company,
            "post",
            f"/postulaciones/{second['id']}/seleccionar",
            200,
        )
        candidates = self.request(
            self.company,
            "get",
            f"/postulaciones/convocatorias/{opening_id}",
            200,
        ).get_json()
        states = {item["id"]: item["estado"] for item in candidates}
        self.assertEqual("rechazada", states[first["id"]])
        self.assertEqual("seleccionada", states[second["id"]])

        self.request(
            self.company,
            "post",
            "/practicas",
            201,
            json={"postulacion_id": second["id"]},
        )
        self.request(
            self.company,
            "post",
            f"/postulaciones/{second['id']}/reconsiderar",
            409,
        )

    def test_deliverables_and_evaluations_can_be_deleted_in_progress(self):
        opening = self.prepare_users_and_job_posting()
        application = self.request(
            self.intern,
            "post",
            f"/postulaciones/convocatorias/{opening['id']}",
            201,
        ).get_json()
        self.request(
            self.company,
            "post",
            f"/postulaciones/{application['id']}/seleccionar",
            200,
        )
        practice = self.request(
            self.company,
            "post",
            "/practicas",
            201,
            json={"postulacion_id": application["id"]},
        ).get_json()
        practice_id = practice["id"]

        uploaded = self.request(
            self.intern,
            "post",
            f"/practicas/{practice_id}/entregables",
            201,
            data={"archivo": (io.BytesIO(b"%PDF removable"), "borrador.pdf")},
            content_type="multipart/form-data",
        ).get_json()
        deliverable_id = self.request(
            self.intern,
            "get",
            f"/practicas/{practice_id}/entregables",
            200,
        ).get_json()[0]["id"]
        evaluation = self.request(
            self.company,
            "post",
            f"/practicas/{practice_id}/evaluar",
            201,
            json={"puntaje": 80},
        )
        self.assertEqual("EN_CURSO", uploaded["estado"])
        evaluation_id = self.request(
            self.company,
            "get",
            f"/practicas/{practice_id}/evaluaciones",
            200,
        ).get_json()[0]["id"]
        self.assertEqual(201, evaluation.status_code)

        self.request(
            self.company,
            "delete",
            f"/practicas/{practice_id}/entregables/{deliverable_id}",
            403,
        )
        self.request(
            self.intern,
            "delete",
            f"/practicas/{practice_id}/evaluaciones/{evaluation_id}",
            403,
        )
        self.request(
            self.intern,
            "delete",
            f"/practicas/{practice_id}/entregables/{deliverable_id}",
            200,
        )
        self.request(
            self.company,
            "delete",
            f"/practicas/{practice_id}/evaluaciones/{evaluation_id}",
            200,
        )
        self.assertEqual(
            [],
            self.request(
                self.intern,
                "get",
                f"/practicas/{practice_id}/entregables",
                200,
            ).get_json(),
        )
        self.assertEqual(
            [],
            self.request(
                self.company,
                "get",
                f"/practicas/{practice_id}/evaluaciones",
                200,
            ).get_json(),
        )

        self.request(
            self.intern,
            "post",
            f"/practicas/{practice_id}/entregables",
            201,
            data={"archivo": (io.BytesIO(b"%PDF final"), "final.pdf")},
            content_type="multipart/form-data",
        )
        final_deliverable_id = self.request(
            self.intern,
            "get",
            f"/practicas/{practice_id}/entregables",
            200,
        ).get_json()[0]["id"]
        self.request(
            self.company,
            "post",
            f"/practicas/{practice_id}/evaluar",
            201,
            json={"puntaje": 90},
        )
        final_evaluation_id = self.request(
            self.company,
            "get",
            f"/practicas/{practice_id}/evaluaciones",
            200,
        ).get_json()[0]["id"]
        self.request(
            self.company,
            "post",
            f"/practicas/{practice_id}/finalizar",
            200,
        )
        self.request(
            self.intern,
            "delete",
            f"/practicas/{practice_id}/entregables/{final_deliverable_id}",
            409,
        )
        self.request(
            self.company,
            "delete",
            f"/practicas/{practice_id}/evaluaciones/{final_evaluation_id}",
            409,
        )

    def test_public_search_filters_job_postings_by_skill_and_query(self):
        backend_opening = self.prepare_users_and_job_posting()
        frontend_opening = self.request(
            self.company,
            "post",
            "/convocatorias",
            201,
            json={
                "titulo": "Frontend React",
                "descripcion": "Desarrollo de interfaces SPA",
                "habilidades_requeridas": ["React", "TypeScript"],
                "beneficios": ["Remoto"],
            },
        ).get_json()
        self.request(
            self.company,
            "post",
            f"/convocatorias/{frontend_opening['id']}/publicar",
            200,
        )

        by_python = self.request(
            self.intern,
            "get",
            "/convocatorias?habilidad=Python",
            200,
        ).get_json()
        by_lowercase = self.request(
            self.intern,
            "get",
            "/convocatorias?habilidad=python",
            200,
        ).get_json()
        by_query_and_skill = self.request(
            self.intern,
            "get",
            "/convocatorias?q=React&habilidad=typescript",
            200,
        ).get_json()
        by_missing_skill = self.request(
            self.intern,
            "get",
            "/convocatorias?habilidad=HabilidadQueNoExiste",
            200,
        ).get_json()

        self.assertEqual([backend_opening["id"]], [item["id"] for item in by_python])
        self.assertEqual([backend_opening["id"]], [item["id"] for item in by_lowercase])
        self.assertEqual([frontend_opening["id"]], [item["id"] for item in by_query_and_skill])
        self.assertEqual([], by_missing_skill)


if __name__ == "__main__":
    unittest.main()
