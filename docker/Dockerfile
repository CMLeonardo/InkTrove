# Container unico (Next.js + FastAPI + PostgreSQL) gerenciado por supervisord,
# conforme constitution.md secao "Stack Tecnologica" (trade-off consciente de
# simplicidade para o MVP local single-user).
FROM python:3.12-slim-bookworm

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
        curl gnupg2 ca-certificates supervisor \
        postgresql postgresql-contrib \
    && curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y --no-install-recommends nodejs \
    && rm -rf /var/lib/apt/lists/*

RUN mkdir -p /var/log/supervisor

WORKDIR /app

COPY backend/ /app/backend/
RUN python3.12 -m venv /app/backend/.venv \
    && /app/backend/.venv/bin/pip install --no-cache-dir /app/backend

COPY frontend/ /app/frontend/
RUN cd /app/frontend && npm ci && npm run build

COPY docker/supervisord.conf /etc/supervisor/conf.d/inktrove.conf

# Volume Docker para persistir os dados do PostgreSQL entre rebuilds do container
# (constitution.md Principio V - Integridade de Dados).
RUN mkdir -p /var/lib/postgresql/data \
    && chown -R postgres:postgres /var/lib/postgresql/data \
    && su postgres -c "/usr/lib/postgresql/15/bin/initdb -D /var/lib/postgresql/data"

RUN su postgres -c "/usr/lib/postgresql/15/bin/pg_ctl -D /var/lib/postgresql/data -l /tmp/initlog start" \
    && sleep 2 \
    && su postgres -c "psql -c \"CREATE USER inktrove WITH PASSWORD 'inktrove' SUPERUSER;\"" \
    && su postgres -c "psql -c \"CREATE DATABASE inktrove OWNER inktrove;\"" \
    && su postgres -c "/usr/lib/postgresql/15/bin/pg_ctl -D /var/lib/postgresql/data stop"
    
VOLUME ["/var/lib/postgresql/data"]

EXPOSE 3000 8000

CMD ["/usr/bin/supervisord", "-c", "/etc/supervisor/supervisord.conf"]
