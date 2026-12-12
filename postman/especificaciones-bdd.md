# Especificaciones BDD de la API de ChambeaYa

Cada característica corresponde a una carpeta de la colección `ChambeaYa.postman_collection.json`, y cada escenario a un request cuyo script de pruebas verifica los pasos **Entonces** con `pm.test`/`pm.expect` (estilo BDD de Chai).

Los escenarios se ejecutan en orden y comparten variables (`token_empresa`, `job_posting_id`, `internship_id`, …): el flujo completo recorre registro → login → convocatoria → postulación → selección → práctica → evaluación → certificado → notificaciones.

## Cómo ejecutarlas

1. Levantar la API con datos de demostración (`flask seed-demo`), por defecto en `http://127.0.0.1:5000`.
2. En Postman: **Import** → `postman/ChambeaYa.postman_collection.json` y `postman/ChambeaYa.postman_environment.json`; seleccionar el entorno *ChambeaYa local*.
3. **Run collection** (Collection Runner) para ejecutar todos los escenarios en orden.
4. Por consola: `npx newman run postman/ChambeaYa.postman_collection.json -e postman/ChambeaYa.postman_environment.json`.
5. Con Docker (mismo comando usado en Jenkins CI):

```bash
docker run --rm --network host --user "$(id -u):$(id -g)" -v "$PWD:/etc/newman" \
  postman/newman:6-alpine run postman/ChambeaYa.postman_collection.json \
  -e postman/ChambeaYa.postman_environment.json \
  --env-var "base_url=http://127.0.0.1:5000" \
  --reporters cli,junit --reporter-junit-export reports/newman.xml
```

Además de los pasos **Entonces** de cada escenario, la colección incluye un script `test` global que valida en los 42 requests que `pm.response.responseTime` sea menor a `max_response_ms` (por defecto `2000` ms en `ChambeaYa.postman_environment.json`).

| Característica | Escenarios | Endpoints |
|---|---|---|
| Sistema: Disponibilidad del servicio | 1 | `GET /health` |
| Identidad: Autenticación y cuentas | 8 | `GET /auth/csrf-token`, `GET /auth/me`, `POST /auth/activate`, `POST /auth/login`, `POST /auth/register` |
| Perfiles: Perfiles de practicante y empresa | 4 | `GET /perfil/me/reputacion`, `GET /perfil/me`, `POST /perfil/me/habilidades` |
| Convocatorias: Gestión de convocatorias | 5 | `GET /convocatorias/mis`, `GET /convocatorias`, `POST /convocatorias/{{job_posting_id}}/publicar`, `POST /convocatorias` |
| Postulaciones: Postulación y selección | 5 | `GET /postulaciones/convocatorias/{{job_posting_id}}`, `GET /postulaciones/me`, `POST /postulaciones/convocatorias/{{job_posting_id}}`, `POST /postulaciones/{{job_application_id}}/seleccionar` |
| Matching: Sugerencias de convocatorias | 2 | `GET /matching/sugerencias`, `POST /matching/calcular` |
| Prácticas: Seguimiento de la práctica | 8 | `GET /practicas/{{internship_id}}/entregables`, `GET /practicas/{{internship_id}}/evaluaciones`, `POST /practicas/{{internship_id}}/entregables`, `POST /practicas/{{internship_id}}/evaluar`, `POST /practicas/{{internship_id}}/finalizar`, `POST /practicas` |
| Certificación: Certificado verificable | 5 | `GET /certificados/practica/{{internship_id}}/pdf`, `GET /certificados/verificar/CERT-NO-EXISTE`, `GET /certificados/verificar/{{qr_code_value}}`, `POST /certificados/{{internship_id}}/emitir` |
| Notificaciones: Notificaciones del usuario | 4 | `GET /notificaciones/no-leidas`, `GET /notificaciones`, `PUT /notificaciones/leer-todas`, `PUT /notificaciones/{{notification_id}}/leer` |

## Sistema

```gherkin
Característica: Disponibilidad del servicio
  Como operador quiero saber si la API está viva para monitorearla.

  # GET /health
  Escenario: Consultar estado del servicio
    Dado la API de ChambeaYa está desplegada
    Cuando se consulta GET /health
    Entonces responde 200
    Y informa el servicio ChambeaYa con estado ok
```

## Identidad

```gherkin
Característica: Autenticación y cuentas
  Como usuario quiero registrarme e iniciar sesión para obtener un token JWT.

  # GET /auth/csrf-token
  Escenario: Obtener token CSRF
    Dado un cliente sin sesión
    Cuando solicita GET /auth/csrf-token
    Entonces responde 200
    Y entrega un csrf_token para las peticiones que modifican datos

  # POST /auth/register
  Escenario: Registrar practicante nuevo
    Dado un correo que no está registrado
    Cuando se registra con contraseña y confirmación iguales
    Entonces responde 201
    Y la cuenta queda en estado pendiente hasta activarla

  # POST /auth/activate
  Escenario: Activar la cuenta registrada
    Dado una cuenta pendiente y su token de activación
    Cuando se envía el token a POST /auth/activate
    Entonces responde 200
    Y la cuenta pasa a estado activo

  # POST /auth/login
  Escenario: Rechazar login con contraseña incorrecta
    Dado la cuenta de empresa de la demo
    Cuando inicia sesión con una contraseña incorrecta
    Entonces responde 401
    Y no entrega ningún token

  # POST /auth/login
  Escenario: Iniciar sesión como empresa
    Dado una empresa con cuenta activa
    Cuando inicia sesión con credenciales válidas
    Entonces responde 200
    Y entrega un access_token JWT con rol empresa

  # POST /auth/login
  Escenario: Iniciar sesión como practicante
    Dado un practicante con cuenta activa
    Cuando inicia sesión con credenciales válidas
    Entonces responde 200
    Y entrega un access_token JWT con rol practicante

  # GET /auth/me
  Escenario: Consultar usuario autenticado
    Dado una empresa autenticada con su token JWT
    Cuando consulta GET /auth/me
    Entonces responde 200
    Y devuelve su correo y rol sin datos sensibles

  # GET /auth/me
  Escenario: Rechazar petición sin token
    Dado un cliente sin token JWT
    Cuando consulta GET /auth/me
    Entonces responde 401 con el error No autenticado
```

## Perfiles

```gherkin
Característica: Perfiles de practicante y empresa
  Como usuario autenticado quiero consultar y completar mi perfil.

  # GET /perfil/me
  Escenario: Consultar perfil del practicante
    Dado un practicante autenticado
    Cuando consulta GET /perfil/me
    Entonces responde 200
    Y devuelve nombres, apellidos y habilidades

  # POST /perfil/me/habilidades
  Escenario: Agregar habilidad al perfil
    Dado un practicante autenticado
    Cuando agrega la habilidad Postman
    Entonces responde 200
    Y la habilidad aparece en su perfil

  # GET /perfil/me/reputacion
  Escenario: Consultar reputación
    Dado un practicante autenticado
    Cuando consulta su reputación
    Entonces responde 200
    Y devuelve un score_reputacion numérico

  # GET /perfil/me
  Escenario: Consultar perfil de empresa
    Dado una empresa autenticada
    Cuando consulta GET /perfil/me
    Entonces responde 200
    Y devuelve su razón social y RUC de 11 dígitos
```

## Convocatorias

```gherkin
Característica: Gestión de convocatorias
  Como empresa quiero crear y publicar convocatorias para recibir postulantes.

  # POST /convocatorias
  Escenario: Crear convocatoria en borrador
    Dado una empresa autenticada con perfil completo
    Cuando crea una convocatoria con título y habilidades requeridas
    Entonces responde 201
    Y la convocatoria queda en estado borrador y sin fecha de publicación

  # POST /convocatorias
  Escenario: Impedir que un practicante cree convocatorias
    Dado un practicante autenticado
    Cuando intenta crear una convocatoria
    Entonces responde 403
    Y no se crea la convocatoria

  # POST /convocatorias/{{job_posting_id}}/publicar
  Escenario: Publicar la convocatoria
    Dado una convocatoria en borrador de la empresa
    Cuando la empresa la publica
    Entonces responde 200
    Y la convocatoria pasa a publicada con fecha de publicación

  # GET /convocatorias
  Escenario: Listar convocatorias públicas
    Dado una convocatoria publicada
    Cuando cualquier visitante consulta GET /convocatorias sin token
    Entonces responde 200
    Y la lista incluye la convocatoria publicada

  # GET /convocatorias/mis
  Escenario: Listar mis convocatorias
    Dado una empresa autenticada con convocatorias
    Cuando consulta GET /convocatorias/mis
    Entonces responde 200
    Y solo ve convocatorias de su propia empresa
```

## Postulaciones

```gherkin
Característica: Postulación y selección
  Como practicante quiero postular, y como empresa quiero seleccionar candidatos.

  # POST /postulaciones/convocatorias/{{job_posting_id}}
  Escenario: Postular a la convocatoria
    Dado un practicante autenticado
    Y una convocatoria publicada
    Cuando postula a la convocatoria
    Entonces responde 201
    Y la postulación queda pendiente

  # POST /postulaciones/convocatorias/{{job_posting_id}}
  Escenario: Rechazar postulación duplicada
    Dado un practicante que ya postuló a la convocatoria
    Cuando vuelve a postular a la misma convocatoria
    Entonces responde 409
    Y no se crea una segunda postulación

  # GET /postulaciones/me
  Escenario: Listar mis postulaciones
    Dado un practicante con postulaciones
    Cuando consulta GET /postulaciones/me
    Entonces responde 200
    Y incluye la postulación con los datos de su convocatoria

  # GET /postulaciones/convocatorias/{{job_posting_id}}
  Escenario: Ver postulantes de la convocatoria
    Dado una empresa dueña de una convocatoria con postulantes
    Cuando consulta sus postulantes
    Entonces responde 200
    Y ve el perfil del practicante postulado

  # POST /postulaciones/{{job_application_id}}/seleccionar
  Escenario: Seleccionar al candidato
    Dado una postulación pendiente en una convocatoria de la empresa
    Cuando la empresa selecciona al candidato
    Entonces responde 200
    Y la postulación pasa a seleccionada
```

## Matching

```gherkin
Característica: Sugerencias de convocatorias
  Como practicante quiero ver convocatorias compatibles con mis habilidades.

  # POST /matching/calcular
  Escenario: Calcular sugerencias
    Dado un practicante con habilidades en su perfil
    Y convocatorias publicadas
    Cuando solicita calcular sus sugerencias
    Entonces responde 200
    Y cada sugerencia trae un score de compatibilidad entre 0 y 100

  # GET /matching/sugerencias
  Escenario: Listar sugerencias
    Dado un practicante con sugerencias calculadas
    Cuando consulta GET /matching/sugerencias
    Entonces responde 200
    Y cada sugerencia indica las habilidades coincidentes
```

## Prácticas

```gherkin
Característica: Seguimiento de la práctica
  Como empresa quiero iniciar, evaluar y finalizar la práctica de un seleccionado.

  # POST /practicas
  Escenario: Iniciar la práctica del seleccionado
    Dado una postulación seleccionada
    Cuando la empresa inicia la práctica
    Entonces responde 201
    Y la práctica queda EN_CURSO

  # POST /practicas/{{internship_id}}/entregables
  Escenario: Subir entregable
    Dado una práctica EN_CURSO del practicante
    Cuando el practicante sube un entregable
    Entonces responde 201

  # GET /practicas/{{internship_id}}/entregables
  Escenario: Listar entregables
    Dado una práctica con un entregable subido
    Cuando se consultan sus entregables
    Entonces responde 200
    Y el entregable aparece con su URL de descarga

  # POST /practicas/{{internship_id}}/evaluar
  Escenario: Registrar evaluación desaprobatoria
    Dado una práctica EN_CURSO
    Cuando la empresa la evalúa con 40 puntos (menos de 60)
    Entonces responde 201

  # POST /practicas/{{internship_id}}/finalizar
  Escenario: Impedir finalizar sin evaluación aprobada
    Dado una práctica cuya única evaluación está desaprobada
    Cuando la empresa intenta finalizarla
    Entonces responde 409
    Y la práctica sigue EN_CURSO

  # POST /practicas/{{internship_id}}/evaluar
  Escenario: Registrar evaluación aprobatoria
    Dado una práctica EN_CURSO
    Cuando la empresa la evalúa con 85 puntos
    Entonces responde 201

  # GET /practicas/{{internship_id}}/evaluaciones
  Escenario: Listar evaluaciones
    Dado una práctica con una evaluación de 40 y otra de 85
    Cuando se consultan sus evaluaciones
    Entonces responde 200
    Y solo la evaluación de 85 figura como aprobada

  # POST /practicas/{{internship_id}}/finalizar
  Escenario: Finalizar la práctica
    Dado una práctica con una evaluación aprobada
    Cuando la empresa la finaliza
    Entonces responde 200
    Y la práctica queda FINALIZADA
```

## Certificación

```gherkin
Característica: Certificado verificable
  Como empresa quiero emitir un certificado que cualquiera pueda verificar por su código QR.

  # POST /certificados/{{internship_id}}/emitir
  Escenario: Emitir certificado
    Dado una práctica FINALIZADA y aprobada de la empresa
    Cuando la empresa emite el certificado
    Entonces responde 201
    Y el certificado trae un código QR y la URL del PDF

  # POST /certificados/{{internship_id}}/emitir
  Escenario: Volver a emitir devuelve el mismo certificado
    Dado una práctica que ya tiene certificado
    Cuando la empresa lo emite otra vez
    Entonces responde 200
    Y devuelve el mismo código QR (la emisión es idempotente)

  # GET /certificados/verificar/{{qr_code_value}}
  Escenario: Verificar certificado por su QR
    Dado un certificado emitido
    Cuando cualquier persona consulta su código QR sin token
    Entonces responde 200
    Y el certificado figura como válido

  # GET /certificados/verificar/CERT-NO-EXISTE
  Escenario: Rechazar código QR inexistente
    Dado un código QR que no corresponde a ningún certificado
    Cuando se intenta verificar
    Entonces responde 404

  # GET /certificados/practica/{{internship_id}}/pdf
  Escenario: Descargar el certificado en PDF
    Dado el practicante dueño de un certificado
    Cuando descarga el PDF
    Entonces responde 200 con un documento application/pdf
```

## Notificaciones

```gherkin
Característica: Notificaciones del usuario
  Como practicante quiero enterarme de lo que pasa con mis postulaciones y prácticas.

  # GET /notificaciones
  Escenario: Listar notificaciones
    Dado un practicante seleccionado, evaluado y certificado
    Cuando consulta sus notificaciones
    Entonces responde 200
    Y recibió la notificación de su certificado

  # PUT /notificaciones/{{notification_id}}/leer
  Escenario: Marcar una notificación como leída
    Dado una notificación no leída del practicante
    Cuando la marca como leída
    Entonces responde 200
    Y confirma que la notificación quedó leída

  # PUT /notificaciones/leer-todas
  Escenario: Marcar todas como leídas
    Dado un practicante con notificaciones sin leer
    Cuando las marca todas como leídas
    Entonces responde 200

  # GET /notificaciones/no-leidas
  Escenario: Contar no leídas
    Dado un practicante que marcó todas sus notificaciones como leídas
    Cuando consulta cuántas tiene sin leer
    Entonces responde 200
    Y la cantidad es 0
```
