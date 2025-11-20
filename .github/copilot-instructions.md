# AI Copilot Guide for fluxor-backend

- This document captures patterns, conventions, and workflows to make AI agents productive in this repo.

**Big picture**

- Backend: FastAPI app split into routing, models, services, and data pipelines. Main entry points live in `app/main.py` and `app/api/main.py`.
- Core math: trajectory solver (`solver.py`) uses RK4 integration with wind velocity functions supplied as Python callables (`wind_vel_x/y/z`).
- Data ingestion/export: `app/services/data_pipeline/{dataset_loader, dataset_exporter}` read NetCDF and write CSV/arrays; supporting helpers live in `ncdf_ops.py` and `types.py`.

**Key components (quick map)**

- `app/api/routes/simulations.py` — REST endpoint `/api/v1/simulations/run` that accepts `SimulationConfigDto` and returns `SimulationResultEntity`.
- `app/models.py` — Pydantic models for input/output payloads.
- `app/services/trajectory/` — solver, config, velocity helpers, and plotting.
- `app/services/expression_parser/parser.py` — restricted math expression compiler; used to build wind-velocity functions from strings.
- `app/core/config.py` — environment config and CORS policy.
- Docker: `docker-compose.yml` and `Dockerfile` describe containerized run via FastAPI.

**Data flow (example from code)**

- Client sends `SimulationConfigDto` with `windVelFuncX/Y/Z` strings; these are compiled via `compile_safe_expr` and wrapped with `make_numeric_f` to form callables.
- `Config` (in `trajectory/config.py`) stores wind functions, drone speed, and time grid; `solver.solve` returns `(xs, ys, zs)` and `(bxs, bys, bzs)`.
- The endpoint builds a `SimulationResultEntity` and returns it (note: current mapping maps `xs`/`ys`/`zs` in a way that may swap axes; see caveat below).

**Important caveat**

- In `app/api/routes/simulations.py`, the result mapping appears to swap axes: `ys=zs` and `zs=ys`. This is visible in the code and should be reviewed when consuming results.

**Conventions & patterns**

- Type aliases live in `app/services/data_pipeline/types.py` (`Float`, `Array`, `Function`).
- Expressions are sandboxed by `compile_safe_expr` with allowed names: `t`, trig/exp funcs, and constants like `pi` and `e`.
- NetCDF IO uses `Dataset` helpers in `ncdf_ops.py` with `pick_slice` and `norm_fill` for clean arrays.

**Run and tests (practical)**

- Local dev: run FastAPI via `uvicorn app.main:app --reload --port 8000` or with Docker: run `docker compose up` (container exposes `127.0.0.1:8000`).
- Endpoint example: `POST http://localhost:8000/api/v1/simulations/run` with JSON body matching `SimulationConfigDto`.

**Dependencies (high level)**

- `pyproject.toml` declares `fastapi[standard]`, `netcdf4`, `numpy`, `plotly`, and `pydantic-settings` in the project block.
- Development helpers: `ruff` in the dev group for linting.

**Concrete references**

- Endpoint: `app/api/routes/simulations.py` (router config and payload handling).
- Solver: `app/services/trajectory/solver.py` and `config.py`.
- Expression parsing: `app/services/expression_parser/parser.py`.
- NetCDF helpers: `app/services/data_pipeline/ncdf_ops.py` and dataset adapters.
- Docker: `docker-compose.yml` and `Dockerfile`.

If anything is unclear or you want more focused sections (e.g., testing, debugging, or data flow diagrams), tell me and I’ll iterate.
