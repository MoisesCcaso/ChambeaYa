FROM python:3.12-slim AS builder

WORKDIR /build

RUN pip install --no-cache-dir "poetry==2.4.3"

COPY pyproject.toml poetry.lock README.md ./
COPY src/main ./src/main

RUN poetry build --format wheel

FROM python:3.12-slim AS runtime

RUN useradd --create-home --uid 1000 chambeaya \
    && python -m venv /opt/chambeaya/venv

COPY --from=builder /build/dist /tmp/dist

RUN /opt/chambeaya/venv/bin/pip install --no-cache-dir /tmp/dist/*.whl \
    && rm -rf /tmp/dist \
    && mkdir -p /data/uploads/entregables \
    && ln -s /data /opt/chambeaya/venv/lib/instance \
    && chown -R chambeaya:chambeaya /opt/chambeaya /data

ENV PATH="/opt/chambeaya/venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FLASK_APP=bootstrap.app:create_app \
    FLASK_HOST=0.0.0.0 \
    CLIENT_HOST=0.0.0.0 \
    DATABASE_URL=sqlite:////data/chambeaya.db

USER chambeaya
WORKDIR /data

EXPOSE 5000 5001

CMD ["chambeaya"]
