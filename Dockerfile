
# syntax=docker/dockerfile:1

ARG PYTHON_VERSION=3.13.14
FROM python:${PYTHON_VERSION}-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

ARG UID=10001

RUN adduser \
    --disabled-password \
    --gecos "" \
    --home /home/appuser \
    --shell /sbin/nologin \
    --uid "${UID}" \
    appuser

# Устанавливаем Chromium и виртуальный дисплей
RUN apt-get update && apt-get install -y --no-install-recommends \
    chromium \
    xvfb \
    && rm -rf /var/lib/apt/lists/*

RUN --mount=type=cache,target=/root/.cache/pip \
    --mount=type=bind,source=requirements.txt,target=requirements.txt \
    python -m pip install -r requirements.txt

RUN mkdir -p /app/downloaded_files && \
    chown -R appuser:appuser /app

COPY --chown=appuser:appuser . .

USER appuser

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
