# Fluxor — Backend

FastAPI service for simulating and returning a drone’s 3D trajectory through a time-varying wind field. Provides a health endpoint, a simulation endpoint, an RK4 trajectory solver, and a safe math expression compiler for wind profiles.

## Features

- Simulation API: `POST /api/v1/simulations/run` with validated DTOs.
- Health check: `GET /api/v1/health` for uptime probes.
- Numerical solver: RK4 integrator with early-stop tolerance.
- Safe expression compiler: whitelisted math over `t` for wind velocity.
- CORS + env-driven config; Dockerized runtime; Vercel serverless deploy.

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
- Types: numpy aliases in `app/services/data_pipeline/types.py`.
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
api/
 index.py                 # Vercel ASGI entrypoint (re-exports app)
app/
 main.py                  # FastAPI app + CORS
 api/
  main.py                # Router wiring
  routes/
   health.py            # GET /health
   simulations.py       # POST /simulations/run
 models/                  # Pydantic DTOs
 services/
  trajectory/            # RK4 solver + config
  expression_parser/     # Safe math expression compiler
  data_pipeline/         # numpy type aliases
tests/                     # Pytest unit tests
```

## Key Files

- `app/api/routes/simulations.py`: Simulation endpoint handling and validation.
- `app/services/trajectory/solver.py`: RK4 integration and early-stop logic.
- `app/services/expression_parser/parser.py`: Safe expression compiler for wind functions.
- `app/services/trajectory/config.py`: Immutable config passed to solver.
- `app/core/config.py`: Env and CORS settings via pydantic-settings.

## Deployment

### Docker

- Docker: `docker compose --env-file .env up --build` (exposes `127.0.0.1:8000`).
- Docs/UI: `/docs` and `/redoc` available unless `ENVIRONMENT=production`.
- Set `FRONTEND_HOST` and `BACKEND_CORS_ORIGINS` for CORS.

### Vercel (serverless)

The repo is wired for Vercel's Python serverless runtime:

- [api/index.py](api/index.py) re-exports the FastAPI `app` as the ASGI handler.
- [vercel.json](vercel.json) rewrites every request to `api/index`, so FastAPI's
  router (including `/api/v1/...`) keeps owning the URL space.
- [requirements.txt](requirements.txt) and [pyproject.toml](pyproject.toml)
  pin only the runtime deps that the API request path actually imports
  (`fastapi`, `numpy`, `pydantic-settings`). Heavy/native deps like
  `matplotlib`, `plotly`, `netcdf4`, `pandas`, and `scipy` are no longer in
  the project, so the deployed bundle stays well under Vercel's 250 MB
  unzipped function limit.
- [.vercelignore](.vercelignore) trims `tests/`, Docker files, and caches
  from the upload.

Deploy:

```sh
npm i -g vercel       # one-time
vercel link           # link to (or create) a Vercel project
vercel --prod         # production deploy
```

Set environment variables in the Vercel dashboard (Project → Settings →
Environment Variables):

- `PROJECT_NAME` (optional; defaults to `"Fluxor"`)
- `ENVIRONMENT` — set to `production` to disable `/docs` and `/redoc`
- `FRONTEND_HOST` — your deployed frontend origin (e.g. `https://fluxor.com`)
- `BACKEND_CORS_ORIGINS` — comma-separated list of any additional allowed origins

Notes / serverless caveats:

- Endpoints are stateless. There are no filesystem writes anywhere in the
  request path; Vercel's filesystem is read-only except for `/tmp`.
- Cold-start: each function instance imports `numpy`, which is the dominant
  cost. The slim dep list keeps cold-start fast.
- Python version is read from [.python-version](.python-version). Lower it to
  `3.12` if Vercel rejects `3.13` for your account (also adjust
  `requires-python` in [pyproject.toml](pyproject.toml) to match).

## Contributing

- Keep DTOs in `app/models/**` and routes in `app/api/routes/**`.
- Run `ruff` and tests before PRs; prefer small, focused changes.
- Use numpy `np.float64` (`Float`) for solver consistency.

## Credits

- Author: <https://github.com/6ixB>
