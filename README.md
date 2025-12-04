# Fluxor — Backend

FastAPI service for simulating and returning a drone’s 3D trajectory through a time-varying wind field. Provides a health endpoint, a simulation endpoint, an RK4 trajectory solver, a safe math expression compiler for wind profiles, and helpers for plotting and NetCDF I/O.

## Features

- Simulation API: `POST /api/v1/simulations/run` with validated DTOs.
- Health check: `GET /api/v1/health` for uptime probes.
- Numerical solver: RK4 integrator with early-stop tolerance.
- Safe expression compiler: whitelisted math over `t` for wind velocity.
- CORS + env-driven config; Dockerized runtime.
- Utilities: 2D/3D plotting helpers; NetCDF loaders/exporters.

## Quick Start

Prerequisites: Python 3.13+, Git. Optional: Docker, uv (recommended).

1) Install deps

```sh
pip install -U uv
uv sync
```

2) Set environment
Create `.env` from `.env.example` and set at least `PROJECT_NAME` (docs disabled when `ENVIRONMENT=production`).

3) Run dev server

```sh
uv run fastapi dev app/main.py --host 127.0.0.1 --port 8000
# or
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

4) Docker (optional)

```sh
docker compose --env-file .env up --build
```

## Environment Variables

- `PROJECT_NAME` (required): Title shown in docs and OpenAPI.
- `ENVIRONMENT`: `local|staging|production` (docs disabled in `production`).
- `FRONTEND_HOST`: Main CORS origin; defaults to `http://localhost:5173`.
- `BACKEND_CORS_ORIGINS`: Comma-separated or JSON list of additional origins.
- `STACK_NAME`: Free-form label (compose).
- `API_V1_STR`: API base path (default `/api/v1`).

## Architecture

- Framework: FastAPI app in `app/main.py` with CORS and versioned router.
- Routing: `app/api/routes/**` for health and simulations.
- Models: Pydantic DTOs in `app/models/**`.
- Solver: RK4 integration in `app/services/trajectory/solver.py` + `config.py`.
- Expressions: sandboxed compiler in `app/services/expression_parser/parser.py`.
- Data pipeline: NetCDF helpers in `app/services/data_pipeline/**`.
- Config: `.env` via `app/core/config.py` (pydantic-settings).

Expression syntax (wind velocity):

- Variable: `t`
- Functions: `sin`, `cos`, `tan`, `asin`, `acos`, `atan`, `sinh`, `cosh`, `tanh`, `exp`, `log`, `log10`, `sqrt`, `pow`, `fabs`, `floor`, `ceil`, `abs`, `min`, `max`
- Constants: `pi`, `e`
- Expressions must evaluate to finite numbers over sampled `t`.

## Data Flow (typical)

1) Client sends `SimulationConfigDto` with `x0,y0,z0`, `droneSpeed`, `steps`, `timeStep`, and `windVelFuncX/Y/Z` (functions of `t`).
2) Backend compiles wind expressions safely and builds a `Config`.
3) RK4 solver integrates position and body-velocity; early stop near origin.
4) Response returns arrays: `ts,xs,ys,zs,bxs,bys,bzs,bs`.

## API Endpoints

- `GET /api/v1/health` → `{ status: "ok", timestamp: <ISO> }`
- `POST /api/v1/simulations/run`
  - Body (SimulationConfigDto):
    - `x0,y0,z0` ∈ [-20, 20]
    - `droneSpeed` ∈ [0, 20]
    - `steps` ∈ [100, 10000]
    - `timeStep` ∈ [0.001, 0.5]
    - `windVelFuncX|Y|Z`: expressions of `t`
  - Result (SimulationResultEntity): lists of equal length for `ts,xs,ys,zs,bxs,bys,bzs,bs`.

## Scripts

- `uv run fastapi dev app/main.py` — Dev server with live reload.
- `uv run uvicorn app.main:app --reload` — Alt dev server.
- `uv run pytest -q` — Run unit tests.
- `uv run ruff check .` — Lint code.

## Project Structure (abridged)

```sh
app/
 main.py                  # FastAPI app + CORS
 api/
  main.py                # Router wiring
  routes/
   health.py            # GET /health
   simulations.py       # POST /simulations/run
 models/                  # Pydantic DTOs
 services/
  trajectory/            # RK4 solver, velocity, plotting
  expression_parser/     # Safe math expression compiler
  data_pipeline/         # NetCDF helpers, loaders/exporters
tests/                     # Pytest unit tests
```

## Key Files

- `app/api/routes/simulations.py`: Simulation endpoint handling and validation.
- `app/services/trajectory/solver.py`: RK4 integration and early-stop logic.
- `app/services/expression_parser/parser.py`: Safe expression compiler for wind functions.
- `app/services/trajectory/config.py`: Immutable config passed to solver.
- `app/core/config.py`: Env and CORS settings via pydantic-settings.

## Deployment

- Docker: `docker compose --env-file .env up --build` (exposes `127.0.0.1:8000`).
- Docs/UI: `/docs` and `/redoc` available unless `ENVIRONMENT=production`.
- Set `FRONTEND_HOST` and `BACKEND_CORS_ORIGINS` for CORS.

## Contributing

- Keep DTOs in `app/models/**` and routes in `app/api/routes/**`.
- Run `ruff` and tests before PRs; prefer small, focused changes.
- Use numpy `np.float64` (`Float`) for solver consistency.

## Credits

- Author: <https://github.com/6ixB>
