#!/bin/sh
# Construye la imagen Docker de ChambeaYa y despliega API + cliente mediante docker compose.
# Persiste la base de datos en un volumen nombrado, realiza respaldo antes de migrar
# y ejecuta rollback automatico a la imagen :previous si fallan los healthchecks.
# Uso: scripts/ci/deploy_docker.sh <state_dir> <api_port> <client_port> [image_tag] [image_name]
set -eu

STATE_DIR=$1
API_PORT=$2
CLIENT_PORT=$3
IMAGE_TAG=${4:-latest}
IMAGE_NAME=${5:-chambeaya}
PROJECT_NAME=${COMPOSE_PROJECT_NAME:-chambeaya}
VOLUME_NAME="${PROJECT_NAME}_chambeaya_data"

mkdir -p "$STATE_DIR"
[ -f "$STATE_DIR/secret_key" ] || python3 -c 'import secrets; print(secrets.token_hex())' > "$STATE_DIR/secret_key"
SECRET_KEY=$(cat "$STATE_DIR/secret_key")

for name in app client; do
    if [ -f "$STATE_DIR/$name.pid" ]; then
        kill "$(cat "$STATE_DIR/$name.pid")" 2>/dev/null || true
        rm -f "$STATE_DIR/$name.pid"
    fi
done

HAS_PREVIOUS=0
if docker image inspect "${IMAGE_NAME}:latest" >/dev/null 2>&1; then
    docker tag "${IMAGE_NAME}:latest" "${IMAGE_NAME}:previous"
    HAS_PREVIOUS=1
fi

docker build -t "${IMAGE_NAME}:${IMAGE_TAG}" .

docker volume create "$VOLUME_NAME" >/dev/null
docker run --rm -v "${VOLUME_NAME}:/data" "${IMAGE_NAME}:${IMAGE_TAG}" \
    sh -c 'if [ -f /data/chambeaya.db ]; then cp /data/chambeaya.db /data/chambeaya.db.bak; fi'

healthy() {
    for _ in $(seq 30); do
        if curl -sf "http://127.0.0.1:$API_PORT/health" >/dev/null \
            && curl -sf "http://127.0.0.1:$CLIENT_PORT/" >/dev/null; then
            return 0
        fi
        sleep 1
    done
    return 1
}

compose_up() {
    CHAMBEAYA_IMAGE="$1" \
    API_PORT="$API_PORT" \
    CLIENT_PORT="$CLIENT_PORT" \
    SECRET_KEY="$SECRET_KEY" \
    COMPOSE_PROJECT_NAME="$PROJECT_NAME" \
        docker compose -p "$PROJECT_NAME" up -d --no-build --force-recreate
}

if compose_up "${IMAGE_NAME}:${IMAGE_TAG}" && healthy; then
    docker tag "${IMAGE_NAME}:${IMAGE_TAG}" "${IMAGE_NAME}:latest"
    echo "ChambeaYa desplegado con Docker: cliente http://127.0.0.1:$CLIENT_PORT, API http://127.0.0.1:$API_PORT (${IMAGE_NAME}:${IMAGE_TAG})"
    exit 0
fi

echo "Fallo el despliegue Docker; logs de los contenedores:" >&2
COMPOSE_PROJECT_NAME="$PROJECT_NAME" docker compose -p "$PROJECT_NAME" logs >&2 || true

docker run --rm -v "${VOLUME_NAME}:/data" "${IMAGE_NAME}:${IMAGE_TAG}" \
    sh -c 'if [ -f /data/chambeaya.db.bak ]; then mv /data/chambeaya.db.bak /data/chambeaya.db; fi' || true

if [ "$HAS_PREVIOUS" -eq 1 ]; then
    echo "Rollback a ${IMAGE_NAME}:previous" >&2
    compose_up "${IMAGE_NAME}:previous" && healthy || echo "La version anterior tampoco responde" >&2
fi
exit 1
