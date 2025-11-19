FROM python:3.13-slim

# Application workspace
WORKDIR /app

# Force immediate log flushing (no stdout buffering)
ENV PYTHONUNBUFFERED=1

# Compile bytecode during installation for faster startup
ENV UV_COMPILE_BYTECODE=1

# Use file-copy mode for uv caching (avoids symlink issues in containers)
ENV UV_LINK_MODE=copy

# Ensure the virtual environment takes precedence over system Python
ENV PATH="/app/.venv/bin:$PATH"

# Make the app importable without installing as a package
ENV PYTHONPATH=/app

# Bring in uv/uvx CLI binaries
COPY --from=ghcr.io/astral-sh/uv:0.5.11 /uv /uvx /bin/

# Install dependency tree only (without app code), maximizing layer caching
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --frozen --no-install-project --no-editable

# Copy project metadata used for final sync
COPY ./pyproject.toml ./uv.lock ./

# Copy all application code
COPY ./app ./

# Perform final install including the project package itself
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-cache --no-editable

# Start FastAPI using the project's venv
CMD ["fastapi", "run", "--workers", "4", "main.py"]