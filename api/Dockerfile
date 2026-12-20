FROM python:3.14-slim AS build

COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /bin/

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy

COPY pyproject.toml uv.lock .python-version README.md ./
RUN uv sync --frozen --no-dev --no-install-project

COPY src ./src
RUN uv sync --frozen --no-dev --no-editable

# Final image: no build tool, and an unprivileged user.
FROM python:3.14-slim

RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/* \
  && rm -rf /usr/local/lib/python3.14/site-packages/* /usr/local/lib/python3.14/ensurepip \
  && useradd --system --uid 10001 --no-create-home app \
  && install -d -o app /data

WORKDIR /app
COPY --from=build /app/.venv ./.venv

ENV PATH="/app/.venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1 API_PORT=8000
USER 10001
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --start-interval=1s \
  CMD ["python", "-c", "import os, urllib.request; urllib.request.urlopen(f\"http://127.0.0.1:{os.environ['API_PORT']}/api/health\")"]
CMD ["sh", "-c", "exec uvicorn learning_app_api.asgi:app --host 0.0.0.0 --port ${API_PORT} --no-server-header"]

# Last, so that a new version does not rebuild the layers above (D-122).
ARG APP_VERSION=dev
ARG APP_COMMIT=
ARG APP_BUILD_DATE=
ENV APP_VERSION=${APP_VERSION} APP_COMMIT=${APP_COMMIT}
LABEL org.opencontainers.image.title="learning-app-api" \
  org.opencontainers.image.version="${APP_VERSION}" \
  org.opencontainers.image.revision="${APP_COMMIT}" \
  org.opencontainers.image.created="${APP_BUILD_DATE}"
