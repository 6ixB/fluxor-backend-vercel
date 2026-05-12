import math

import numpy as np
import pytest

from app.services.data_pipeline.types import Float
from app.services.trajectory.config import Config
from app.services.trajectory.solver import solve


def _zero_wind(_t: Float) -> Float:
    return Float(0.0)


def _const_wind(value: float):
    v = Float(value)

    def f(_t: Float) -> Float:
        return v

    return f


def _make_config(**overrides) -> Config:
    defaults = dict(
        wind_vel_x=_zero_wind,
        wind_vel_y=_zero_wind,
        wind_vel_z=_zero_wind,
        drone_speed=Float(0.5),
        dt=Float(0.1),
        steps=50,
        x0=Float(1.0),
        y0=Float(0.0),
        z0=Float(0.0),
        t0=Float(0.0),
    )
    defaults.update(overrides)
    return Config(**defaults)


# ----- shapes / dtype -----


def test_returns_two_triples_of_arrays():
    pos, vel = solve(_make_config())
    assert len(pos) == 3 and len(vel) == 3
    for arr in pos + vel:
        assert isinstance(arr, np.ndarray)
        assert arr.dtype == np.float64


def test_arrays_have_length_equal_to_steps():
    conf = _make_config(steps=123)
    pos, vel = solve(conf)
    for arr in pos + vel:
        assert arr.shape == (123,)


def test_initial_state_recorded_at_index_zero():
    conf = _make_config(x0=Float(3.0), y0=Float(-2.0), z0=Float(1.5))
    (xs, ys, zs), (bxs, bys, bzs) = solve(conf)
    assert xs[0] == 3.0 and ys[0] == -2.0 and zs[0] == 1.5
    # initial drone velocity magnitude equals drone_speed (heading toward origin)
    mag = math.sqrt(bxs[0] ** 2 + bys[0] ** 2 + bzs[0] ** 2)
    assert mag == pytest.approx(float(conf.drone_speed))


# ----- invariants -----


def test_no_nan_anywhere_in_zero_wind_run():
    pos, vel = solve(_make_config(steps=200))
    for arr in pos + vel:
        assert not np.isnan(arr).any()


def test_starts_at_origin_stays_zero_with_zero_wind():
    conf = _make_config(x0=Float(0.0), y0=Float(0.0), z0=Float(0.0), steps=10)
    (xs, ys, zs), (bxs, bys, bzs) = solve(conf)
    assert np.allclose(xs, 0.0)
    assert np.allclose(ys, 0.0)
    assert np.allclose(zs, 0.0)
    assert np.allclose(bxs, 0.0)
    assert np.allclose(bys, 0.0)
    assert np.allclose(bzs, 0.0)


def test_zero_wind_drone_distance_monotonic_decrease():
    conf = _make_config(x0=Float(5.0), y0=Float(5.0), z0=Float(5.0), steps=300)
    (xs, ys, zs), _ = solve(conf)
    d = np.sqrt(xs * xs + ys * ys + zs * zs)
    # strict decrease until early stop freezes the remainder
    diffs = np.diff(d)
    assert (diffs <= 1e-12).all()


def test_drone_velocity_magnitude_equals_drone_speed_when_far_from_origin():
    conf = _make_config(
        x0=Float(10.0), y0=Float(10.0), z0=Float(10.0), drone_speed=Float(2.0), steps=5
    )
    _, (bxs, bys, bzs) = solve(conf)
    mags = np.sqrt(bxs * bxs + bys * bys + bzs * bzs)
    # before any early-stop freeze, magnitudes should match drone_speed
    assert np.allclose(mags[:5], 2.0, atol=1e-9)


def test_drone_velocity_parallel_to_position_vector():
    # b = drone_speed * pos / |pos| — components parallel to position;
    # the position derivative `wind - b` then drives motion toward origin.
    conf = _make_config(x0=Float(3.0), y0=Float(4.0), z0=Float(0.0), drone_speed=Float(1.0))
    _, (bxs, bys, bzs) = solve(conf)
    assert bxs[0] == pytest.approx(0.6, abs=1e-9)
    assert bys[0] == pytest.approx(0.8, abs=1e-9)
    assert bzs[0] == pytest.approx(0.0, abs=1e-9)


# ----- wind interaction -----


def test_zero_drone_speed_follows_wind_exactly():
    # with drone_speed=0, dx = wind exactly, so x grows linearly with constant wind
    conf = _make_config(
        wind_vel_x=_const_wind(1.0),
        wind_vel_y=_const_wind(0.0),
        wind_vel_z=_const_wind(0.0),
        drone_speed=Float(0.0),
        dt=Float(0.05),
        steps=20,
        x0=Float(0.0),
        y0=Float(0.0),
        z0=Float(0.0),
    )
    (xs, ys, zs), (bxs, bys, bzs) = solve(conf)
    # exact RK4 of constant ODE: x_n = n*dt
    expected_x = np.arange(20) * 0.05
    assert np.allclose(xs, expected_x, atol=1e-12)
    assert np.allclose(ys, 0.0)
    assert np.allclose(zs, 0.0)
    # drone velocity components stay zero (origin or drone_speed=0)
    assert np.allclose(bxs, 0.0)
    assert np.allclose(bys, 0.0)
    assert np.allclose(bzs, 0.0)


def test_balanced_wind_and_drone_speed_holds_position():
    # drone heading toward origin at speed 1 along -x; wind pushing +x at 1
    # net velocity should be zero from initial position (5, 0, 0)
    conf = _make_config(
        wind_vel_x=_const_wind(1.0),
        wind_vel_y=_const_wind(0.0),
        wind_vel_z=_const_wind(0.0),
        drone_speed=Float(1.0),
        dt=Float(0.05),
        steps=30,
        x0=Float(5.0),
        y0=Float(0.0),
        z0=Float(0.0),
    )
    (xs, ys, zs), _ = solve(conf)
    assert np.allclose(xs, 5.0, atol=1e-9)
    assert np.allclose(ys, 0.0, atol=1e-9)
    assert np.allclose(zs, 0.0, atol=1e-9)


def test_wind_function_receives_advancing_time():
    seen_times = []

    def recorder(t: Float) -> Float:
        seen_times.append(float(t))
        return Float(0.0)

    conf = _make_config(
        wind_vel_x=recorder,
        steps=5,
        dt=Float(0.25),
        t0=Float(10.0),
    )
    solve(conf)
    # RK4 samples t, t+h/2, t+h/2, t+h per step; must span the configured range
    assert min(seen_times) == pytest.approx(10.0)
    assert max(seen_times) >= 10.0 + 0.25 * 3  # at least up to last step's t+h


# ----- early stop -----


def test_early_stop_freezes_remainder_at_last_state():
    # x0 = 1.5 * stop_tol; one step closes the gap below stop_tol.
    conf = _make_config(
        x0=Float(0.0015),
        y0=Float(0.0),
        z0=Float(0.0),
        drone_speed=Float(1.0),
        dt=Float(0.001),
        steps=100,
    )
    (xs, ys, zs), (bxs, bys, bzs) = solve(conf)

    # step 0 is the starting position; step 1 is inside stop_tol → freeze fires
    assert xs[0] == pytest.approx(0.0015)
    # entries 1..end share one value
    assert np.all(xs[1:] == xs[1])
    assert np.all(ys == 0.0)
    assert np.all(zs == 0.0)
    # initial drone velocity is nonzero, then zero after freeze
    assert abs(bxs[0]) == pytest.approx(1.0)
    assert np.all(bxs[1:] == 0.0)
    assert np.all(bys == 0.0)
    assert np.all(bzs == 0.0)


def test_early_stop_does_not_run_to_full_steps():
    # ensure the inner loop actually broke — record how many wind calls happen
    calls = {"n": 0}

    def counting_zero(_t: Float) -> Float:
        calls["n"] += 1
        return Float(0.0)

    conf = _make_config(
        wind_vel_x=counting_zero,
        wind_vel_y=counting_zero,
        wind_vel_z=counting_zero,
        x0=Float(0.0005),  # already inside stop_tol
        y0=Float(0.0),
        z0=Float(0.0),
        steps=1000,
    )
    solve(conf)
    # without early stop, RK4 calls wind funcs ~ 4 * 3 * (steps-1) = ~12000 times
    assert calls["n"] < 100


def test_no_early_stop_when_drone_never_reaches_origin():
    # wind continuously pushes equal to drone speed → drone never closes the gap
    conf = _make_config(
        wind_vel_x=_const_wind(0.5),
        drone_speed=Float(0.5),
        dt=Float(0.05),
        steps=40,
        x0=Float(5.0),
        y0=Float(0.0),
        z0=Float(0.0),
    )
    _, (bxs, bys, bzs) = solve(conf)
    # bx magnitude stays near drone_speed throughout — no freeze to zero
    mags = np.sqrt(bxs * bxs + bys * bys + bzs * bzs)
    assert np.all(mags > 0.49)


# ----- error handling -----


def test_raises_value_error_for_non_positive_dt():
    with pytest.raises(ValueError, match="Dt must be > 0"):
        solve(_make_config(dt=Float(0.0)))
    with pytest.raises(ValueError, match="Dt must be > 0"):
        solve(_make_config(dt=Float(-0.1)))


def test_raises_value_error_for_too_few_steps():
    with pytest.raises(ValueError, match="Steps must be > 1"):
        solve(_make_config(steps=1))
    with pytest.raises(ValueError, match="Steps must be > 1"):
        solve(_make_config(steps=0))


def test_raises_runtime_error_when_wind_produces_nan():
    def nan_wind(_t: Float) -> Float:
        return Float("nan")

    conf = _make_config(wind_vel_x=nan_wind, steps=10)
    with pytest.raises(RuntimeError, match="NaN at step"):
        solve(conf)
