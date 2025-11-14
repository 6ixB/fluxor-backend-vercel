FROM python:3.13

ENV PYTHONUNBUFFERED=1

WORKDIR /app/

# Install uv
COPY --from=ghcr.io/astral-sh/uv:0.5.11 /uv /uvx /bin/

# Put virtualenv first in PATH
ENV PATH="/app/.venv/bin:$PATH"

# Bytecode compilation
ENV UV_COMPILE_BYTECODE=1

# uv caching mode
ENV UV_LINK_MODE=copy

# Install dependencies only (cached)
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --frozen --no-install-project

ENV PYTHONPATH=/app

# Copy project configuration
COPY ./pyproject.toml ./uv.lock /app/

# Copy application code
COPY ./app /app/app

# Final install including project code
RUN --mount=type=cache,target=/root/.cache/uv uv sync

CMD ["fastapi", "run", "--workers", "4", "app/main.py"]