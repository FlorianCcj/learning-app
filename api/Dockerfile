FROM python:3.14-slim

COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /uvx /bin/

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy

COPY pyproject.toml uv.lock .python-version README.md ./
RUN uv sync --frozen --no-dev --no-install-project

COPY src ./src
RUN uv sync --frozen --no-dev

ENV API_PORT=8000
EXPOSE 8000
CMD ["sh", "-c", "uv run --no-sync fastapi run src/learning_app_api/main.py --host 0.0.0.0 --port ${API_PORT}"]
