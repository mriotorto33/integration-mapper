FROM python:3.12-slim-bookworm

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml README.md ./
COPY app ./app
COPY config ./config
COPY integrations ./integrations
COPY migrations ./migrations
COPY scripts ./scripts

RUN pip install --upgrade pip \
    && pip install ".[dev]"

RUN useradd --create-home --uid 10001 --system appuser \
    && chown -R appuser:appuser /app

USER appuser