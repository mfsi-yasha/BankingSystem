# ── Stage 1: Builder ──────────────────────────────────────────────────────────
FROM python:3.13-slim AS builder

WORKDIR /build

RUN pip install poetry poetry-plugin-export

COPY pyproject.toml poetry.lock ./
RUN poetry export -f requirements.txt --output requirements.txt --without-hashes \
    && pip install --no-cache-dir --ignore-installed --prefix=/install -r requirements.txt

# ── Stage 2: Runtime ─────────────────────────────────────────────────────────
FROM python:3.13-slim

LABEL maintainer="banking-team" \
      service="frontend_ui"

WORKDIR /app

COPY --from=builder /install /usr/local
COPY . .

EXPOSE 3000

CMD ["python", "app.py"]
