# Guía de Arranque Completo — ChambeaYa (CI/CD + Demo)

Guía rápida para encender en orden todos los servicios necesarios para desarrollo, pruebas automáticas del pipeline en **Jenkins** y la sustentación del proyecto.

---

## Tabla resumen de servicios y puertos

| Servicio | Puerto / URL | Propósito |
|---|---|---|
| **Docker** | Socket `/var/run/docker.sock` | Ejecuta Newman, OWASP ZAP, contenedores de ChambeaYa y SonarQube (si corre en contenedor) |
| **SonarQube** | `http://localhost:9000` | Análisis estático de código y Quality Gate |
| **Jenkins** | `http://localhost:8081` | Pipeline CI/CD declarativo (`Jenkinsfile`) |
| **Smee (`smee-client@2`)** | `https://smee.io/RanurHqTKodNfDAz` → `http://localhost:8081/github-webhook/` | Reenvía en tiempo real los eventos `push` de GitHub hacia Jenkins local |
| **ChambeaYa API REST** | `http://127.0.0.1:5000` (`/health`, `/docs/`, `/openapi.json`) | Backend Flask + SQLite (desplegado por Jenkins o Docker Compose) |
| **ChambeaYa Cliente Web** | `http://127.0.0.1:5001` | Interfaz web Flask (Jinja2 + JS nativo) |
| **Staging efímero (Jenkins)** | `127.0.0.1:5002` (API) · `127.0.0.1:5003` (Cliente) | Entorno temporal donde corren JMeter, Selenium, Newman y OWASP ZAP |

---

## 1. Encender Docker

```bash
sudo systemctl start docker
systemctl is-active docker
docker ps
```

*(Asegúrate de que tanto tu usuario como el usuario `jenkins` pertenezcan al grupo `docker`: `groups jenkins`.)*

---

## 2. Encender SonarQube (`:9000`)

### Si SonarQube corre en Docker (lo más habitual)
```bash
# Ver el nombre del contenedor (ej. sonarqube)
docker ps -a --format "table {{.Names}}\t{{.Image}}\t{{.Status}}"

# Iniciar el contenedor
docker start sonarqube
```

*(Si lo instalaste nativo en `/opt/sonarqube` o como servicio systemd, usa `sudo systemctl start sonarqube` o `/opt/sonarqube/bin/linux-x86-64/sonar.sh start`.)*

### Verificar que ya levantó (tarda ~30–60 s)
```bash
curl -s http://localhost:9000/api/system/status
# Esperado: {"id":"...","version":"...","status":"UP"}
```

> **Recordatorio Quality Gate:** en SonarQube (*Administration → Configuration → Webhooks*) debe existir el webhook hacia `http://localhost:8081/sonarqube-webhook/` (y en *Administration → Security*, desactivar *Enable local webhooks validation* si rechaza `localhost`).

---

## 3. Encender Jenkins (`:8081`)

```bash
sudo systemctl start jenkins
systemctl status jenkins --no-pager
curl -I http://localhost:8081/login
```

### Checklist rápido de configuración en el Job de Jenkins
- **Plugins:** `GitHub`, `SonarQube Scanner`, `JUnit`, `Pipeline`, `Workspace Cleanup`, `Timestamper`.
- **Herramientas / Variables:** `JMETER_HOME` apuntando a Apache JMeter 5.6.3, servidor `SonarQube` y tool `sonar-scanner`.
- **Job → Configure:**
  - *GitHub project:* `https://github.com/MoisesCcaso/ChambeaYa/`
  - *Triggers:* **GitHub hook trigger for GITScm polling** (declarado también en `Jenkinsfile` con `triggers { githubPush() }`).
  - *SCM (Git):* `https://github.com/MoisesCcaso/ChambeaYa.git`
  - *Branches to build:* `*/development` y `*/main`
  - *Script Path:* `Jenkinsfile`
- **Opcional (Docker Hub):** en *Manage Jenkins → Credentials* crear `dockerhub-creds` (*Username with password* con token de Docker Hub) y definir la variable global `DOCKER_REPO=<usuario>/chambeaya`.

---

## 4. Encender `smee-client@2` (trigger automático por commit)

Abre una terminal dedicada y déjala abierta mientras quieras que los `git push` disparen Jenkins automáticamente:

```bash
npx smee-client@2 -u https://smee.io/RanurHqTKodNfDAz -t http://localhost:8081/github-webhook/
```

Debe imprimir exactamente (con la `/` final):
```text
Forwarding https://smee.io/RanurHqTKodNfDAz to http://localhost:8081/github-webhook/
```

> [!IMPORTANT]
> Usa **`smee-client@2`** y **no** la versión 5 (`smee-client@5`), porque la v5 elimina la `/` final de `/github-webhook/`, provocando redirecciones 302 y errores **`405 Method Not Allowed`** en Jenkins.

### Comprobación rápida del endpoint webhook
```bash
curl -i -X POST http://localhost:8081/github-webhook/ \
  -H "Content-Type: application/json" \
  -H "X-GitHub-Event: ping" \
  -d '{}'
# Esperado: HTTP/1.1 200 OK
```

*(En GitHub → `MoisesCcaso/ChambeaYa` → **Settings → Webhooks**, la Payload URL debe ser `https://smee.io/RanurHqTKodNfDAz`, tipo `application/json`, evento `push`.)*

---

## 5. Verificar y liberar puertos `5000` y `5001`

Antes de correr el stage `Despliegue` en Jenkins, si levantaste la app manualmente en tu PC, asegúrate de liberar `:5000` y `:5001` si quedaron ocupados por otro proceso:

```bash
# Ver qué ocupa los puertos 5000 y 5001
sudo ss -tlnp '( sport = :5000 or sport = :5001 )'

# Si es un proceso Python/Flask local:
sudo fuser -k 5000/tcp 5001/tcp

# Si son contenedores de Docker Compose previos:
docker compose -p chambeaya down
```

---

## 6. Levantar ChambeaYa manualmente (opcional fuera de Jenkins)

### Opción A — Con Docker Compose
```bash
docker compose up --build -d
docker compose ps
# API:     http://127.0.0.1:5000/health  |  Swagger: http://127.0.0.1:5000/docs/
# Cliente: http://127.0.0.1:5001/
```
Para detener:
```bash
docker compose down
```

### Opción B — En modo demo local (Poetry + SQLite demo)
```bash
scripts/demo_reset.sh            # usa --no-reset para conservar datos
```
Credenciales demo por defecto (`DEMO_PASSWORD=Demo1234`):
- **Practicante:** `practicante@demo.local` / `Demo1234`
- **Empresa:** `empresa@demo.local` / `Demo1234`

---

## 7. Checklist del día de la sustentación (5 minutos antes)

1. Encender Docker (`sudo systemctl start docker`).
2. Encender SonarQube (`docker start sonarqube`) y confirmar `"status":"UP"` en `http://localhost:9000/api/system/status`.
3. Encender Jenkins (`sudo systemctl start jenkins`) y abrir `http://localhost:8081`.
4. Iniciar `npx smee-client@2 -u https://smee.io/RanurHqTKodNfDAz -t http://localhost:8081/github-webhook/` en una terminal visible.
5. Verificar que los puertos `5000` y `5001` no estén bloqueados por una demo manual (`sudo ss -tlnp '( sport = :5000 or sport = :5001 )'`).
6. Para demostrar CI/CD en vivo: hacer un `git push` (o mergear un PR) → verificar en la terminal de `smee` el `POST ... 200` → mostrar en Jenkins `Started by GitHub push` → esperar las etapas hasta el despliegue Docker en `:5000` y `:5001`.
7. Abrir en el navegador:
   - Cliente web: `http://127.0.0.1:5001`
   - Swagger UI (OpenAPI): `http://127.0.0.1:5000/docs/`
   - SonarQube: `http://localhost:9000`

---

## 8. Apagar todo limpiamente y solución de errores frecuentes

### Apagar servicios
```bash
# Detener smee-client con Ctrl+C en su terminal
docker compose -p chambeaya down   # si levantaste contenedores manuales/despliegue
docker stop sonarqube
sudo systemctl stop jenkins
```

### Errores frecuentes
| Síntoma | Causa probable | Solución |
|---|---|---|
| `POST http://localhost:8081/github-webhook/ - 405` en `smee` | `smee-client@5` quitó la `/` final de la URL | Usar `npx smee-client@2 -u ... -t http://localhost:8081/github-webhook/` |
| `El puerto 5000 esta ocupado por otro proceso` | Proceso Flask/demo o contenedor previo en `:5000` | `sudo fuser -k 5000/tcp 5001/tcp` o `docker compose -p chambeaya down` |
| Pipeline se queda esperando en `Quality Gate` | SonarQube apagado o sin webhook a `:8081/sonarqube-webhook/` | Verificar `curl http://localhost:9000/api/system/status` y el webhook en SonarQube |
| `Permission denied` en `git push` | Confusión entre clones de cuenta UNSA y personal | Trabajar `MoisesCcaso/ChambeaYa` desde `/home/shiarowo/UNSA/IS2/ChambeaYa` (`github-unsa`) y `Shiar-owo/ChambeaYa` desde `/home/shiarowo/PERSONAL/ChambeaYa` (`github-personal`) |
