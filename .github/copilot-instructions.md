# AI Copilot Guide for fluxor-backend

- This document captures patterns, conventions, and workflows to make AI agents productive in this repo.

**Big picture**

- Backend: FastAPI app split into routing, models, and services. Main entry points live in `app/main.py` and `app/api/main.py`.
- Core math: trajectory solver (`solver.py`) uses RK4 integration with wind velocity functions supplied as Python callables (`wind_vel_x/y/z`).
- Deploy targets: Docker (see `Dockerfile`/`docker-compose.yml`) and Vercel serverless (`api/index.py` + `vercel.json`).

**Key components (quick map)**

- `api/index.py` — Vercel ASGI entrypoint; re-exports `app` from `app/main.py`.
- `app/api/routes/simulations.py` — REST endpoint `/api/v1/simulations/run` that accepts `SimulationConfigDto` and returns `SimulationResultEntity`.
- `app/api/routes/health.py` — `GET /api/v1/health` liveness probe.
- `app/models/` — Pydantic DTOs for input/output payloads.
- `app/services/trajectory/` — RK4 solver and immutable `Config`.
- `app/services/expression_parser/parser.py` — restricted math expression compiler; used to build wind-velocity functions from strings.
- `app/services/data_pipeline/types.py` — numpy type aliases (`Float`, `Array`, `Function`).
- `app/core/config.py` — environment config and CORS policy.

**Data flow (example from code)**

- Client sends `SimulationConfigDto` with `windVelFuncX/Y/Z` strings; these are compiled via `compile_safe_expr` and wrapped with `make_numeric_f` to form callables.
- `Config` (in `trajectory/config.py`) stores wind functions, drone speed, and time grid; `solver.solve` returns `(xs, ys, zs)` and `(bxs, bys, bzs)`.
- The endpoint builds a `SimulationResultEntity` and returns it.

**Conventions & patterns**

- Type aliases live in `app/services/data_pipeline/types.py` (`Float`, `Array`, `Function`).
- Expressions are sandboxed by `compile_safe_expr` with allowed names: `t`, trig/exp funcs, and constants like `pi` and `e`.
- Endpoints are stateless — no filesystem writes anywhere in the request path (required for Vercel).

**Run and tests (practical)**

- Local dev: `uv run fastapi dev app/main.py` or with Docker: `docker compose up` (container exposes `127.0.0.1:8000`).
- Endpoint example: `POST http://localhost:8000/api/v1/simulations/run` with JSON body matching `SimulationConfigDto`.
- Vercel deploy: `vercel --prod` (see README for env-var setup).

**Dependencies (high level)**

- `pyproject.toml` and `requirements.txt` declare `fastapi[standard]`, `numpy`, and `pydantic-settings` as runtime deps.
- Development helpers (dev group): `pytest` for tests, `ruff` for linting.

**Concrete references**

- Endpoint: `app/api/routes/simulations.py` (router config and payload handling).
- Solver: `app/services/trajectory/solver.py` and `config.py`.
- Expression parsing: `app/services/expression_parser/parser.py`.
- Vercel wiring: `api/index.py`, `vercel.json`, `.vercelignore`.
- Docker: `docker-compose.yml` and `Dockerfile`.

If anything is unclear or you want more focused sections (e.g., testing, debugging, or data flow diagrams), tell me and I'll iterate.
