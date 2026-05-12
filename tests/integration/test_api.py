import math

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.core.config import settings


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def _valid_payload(**overrides) -> dict:
    payload = dict(
        x0=5.0,
        y0=5.0,
        z0=5.0,
        droneSpeed=1.0,
        steps=200,
        timeStep=0.05,
        windVelFuncX="0",
        windVelFuncY="0",
        windVelFuncZ="0",
    )
    payload.update(overrides)
    return payload


# ----- health -----


def test_health_returns_ok(client: TestClient):
    r = client.get(f"{settings.API_V1_STR}/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert "timestamp" in body


# ----- simulation: happy path -----


def test_run_simulation_zero_wind_happy_path(client: TestClient):
    r = client.post(f"{settings.API_V1_STR}/simulations/run", json=_valid_payload())
    assert r.status_code == 200, r.text
    body = r.json()
    for field in ("ts", "xs", "ys", "zs", "bxs", "bys", "bzs", "bs"):
        assert field in body
        assert isinstance(body[field], list)
        assert len(body[field]) == 200
    # zero wind, drone heads toward origin → strictly closing distance
    d0 = math.sqrt(body["xs"][0] ** 2 + body["ys"][0] ** 2 + body["zs"][0] ** 2)
    d_last = math.sqrt(
        body["xs"][-1] ** 2 + body["ys"][-1] ** 2 + body["zs"][-1] ** 2
    )
    assert d_last < d0


def test_run_simulation_ts_starts_at_zero_and_uses_time_step(client: TestClient):
    payload = _valid_payload(steps=100, timeStep=0.1)
    r = client.post(f"{settings.API_V1_STR}/simulations/run", json=payload)
    assert r.status_code == 200
    ts = r.json()["ts"]
    assert ts[0] == pytest.approx(0.0)
    assert ts[1] == pytest.approx(0.1)
    assert ts[-1] == pytest.approx(0.1 * 99)


def test_run_simulation_bs_matches_componentwise_magnitude(client: TestClient):
    r = client.post(
        f"{settings.API_V1_STR}/simulations/run",
        json=_valid_payload(droneSpeed=2.0, x0=10.0, y0=10.0, z0=10.0),
    )
    body = r.json()
    bxs, bys, bzs, bs = body["bxs"], body["bys"], body["bzs"], body["bs"]
    for bx, by, bz, b in zip(bxs, bys, bzs, bs):
        assert b == pytest.approx(math.sqrt(bx * bx + by * by + bz * bz), abs=1e-9)


def test_run_simulation_with_nontrivial_wind(client: TestClient):
    r = client.post(
        f"{settings.API_V1_STR}/simulations/run",
        json=_valid_payload(
            windVelFuncX="sin(t)",
            windVelFuncY="cos(t) * 0.3",
            windVelFuncZ="0.1",
        ),
    )
    assert r.status_code == 200
    body = r.json()
    assert len(body["ts"]) == 200
    # no NaN/inf in response
    for field in ("xs", "ys", "zs", "bxs", "bys", "bzs", "bs"):
        for v in body[field]:
            assert math.isfinite(v)


# ----- simulation: validation errors -----


def test_rejects_invalid_expression(client: TestClient):
    r = client.post(
        f"{settings.API_V1_STR}/simulations/run",
        json=_valid_payload(windVelFuncX="open('secrets')"),
    )
    assert r.status_code == 400
    assert "Function not allowed" in r.json()["detail"]


def test_rejects_expression_with_unknown_name(client: TestClient):
    r = client.post(
        f"{settings.API_V1_STR}/simulations/run",
        json=_valid_payload(windVelFuncY="x + 1"),
    )
    assert r.status_code == 400
    assert "Name not allowed" in r.json()["detail"]


def test_rejects_expression_that_evaluates_to_non_finite(client: TestClient):
    # 1e500 parses to a literal +inf without raising any warning;
    # the route's np.isfinite guard should reject it as 400.
    r = client.post(
        f"{settings.API_V1_STR}/simulations/run",
        json=_valid_payload(windVelFuncZ="1e500"),
    )
    assert r.status_code == 400
    assert "non-finite" in r.json()["detail"]


def test_rejects_empty_expression(client: TestClient):
    r = client.post(
        f"{settings.API_V1_STR}/simulations/run",
        json=_valid_payload(windVelFuncX="   "),
    )
    assert r.status_code == 422  # Pydantic field_validator


@pytest.mark.parametrize(
    "field,value",
    [
        ("x0", 100.0),  # outside ±20
        ("y0", -100.0),
        ("z0", 999.0),
        ("droneSpeed", -1.0),
        ("droneSpeed", 50.0),
        ("steps", 50),  # < 100
        ("steps", 999_999),  # > 10_000
        ("timeStep", 0.0),  # < 0.001
        ("timeStep", 1.0),  # > 0.5
    ],
)
def test_rejects_out_of_range_inputs(client: TestClient, field: str, value: float):
    r = client.post(
        f"{settings.API_V1_STR}/simulations/run",
        json=_valid_payload(**{field: value}),
    )
    assert r.status_code == 422


def test_rejects_missing_fields(client: TestClient):
    payload = _valid_payload()
    del payload["windVelFuncX"]
    r = client.post(f"{settings.API_V1_STR}/simulations/run", json=payload)
    assert r.status_code == 422


# ----- simulation: response shape -----


def test_all_response_arrays_have_equal_length(client: TestClient):
    r = client.post(
        f"{settings.API_V1_STR}/simulations/run",
        json=_valid_payload(steps=345),
    )
    body = r.json()
    lengths = {k: len(body[k]) for k in ("ts", "xs", "ys", "zs", "bxs", "bys", "bzs", "bs")}
    assert len(set(lengths.values())) == 1
    assert next(iter(lengths.values())) == 345
