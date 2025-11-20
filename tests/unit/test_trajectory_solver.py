import numpy as np
import pytest

from app.services.trajectory.solver import solve
from app.services.trajectory.config import Config
from app.services.data_pipeline.types import Float


def _zero_wind(_t: Float) -> Float:
    return Float(0.0)


def test_solver_basic_zero_wind_shapes_no_nan():
    conf = Config(
        wind_vel_x=_zero_wind,
        wind_vel_y=_zero_wind,
        wind_vel_z=_zero_wind,
        drone_speed=Float(0.5),
        dt=Float(0.2),
        steps=5,
        x0=Float(1.0),
        y0=Float(0.0),
        z0=Float(0.0),
    )

    (xs, ys, zs), (bxs, bys, bzs) = solve(conf)

    assert len(xs) == conf.steps
    assert len(ys) == conf.steps
    assert len(zs) == conf.steps
    assert len(bxs) == conf.steps
    assert len(bys) == conf.steps
    assert len(bzs) == conf.steps

    for arr in (xs, ys, zs, bxs, bys, bzs):
        assert isinstance(arr, np.ndarray)
        assert arr.dtype == np.float64
        assert not np.isnan(arr).any()

    # Distances should not increase dramatically; expect inward motion for zero wind
    d0 = float(np.sqrt(xs[0] ** 2 + ys[0] ** 2 + zs[0] ** 2))
    for i in range(1, conf.steps):
        di = float(np.sqrt(xs[i] ** 2 + ys[i] ** 2 + zs[i] ** 2))
        assert di <= d0 or di <= float(
            np.sqrt(xs[i - 1] ** 2 + ys[i - 1] ** 2 + zs[i - 1] ** 2)
        )


def test_solver_starts_at_origin_stays_zero_with_zero_wind():
    conf = Config(
        wind_vel_x=_zero_wind,
        wind_vel_y=_zero_wind,
        wind_vel_z=_zero_wind,
        drone_speed=Float(0.5),
        dt=Float(0.1),
        steps=3,
        x0=Float(0.0),
        y0=Float(0.0),
        z0=Float(0.0),
    )
    (xs, ys, zs), (bxs, bys, bzs) = solve(conf)
    assert np.allclose(xs, 0.0)
    assert np.allclose(ys, 0.0)
    assert np.allclose(zs, 0.0)
    assert np.allclose(bxs, 0.0)
    assert np.allclose(bys, 0.0)
    assert np.allclose(bzs, 0.0)


def test_solver_invalid_parameters():
    # invalid dt
    conf_dt = Config(
        wind_vel_x=_zero_wind,
        wind_vel_y=_zero_wind,
        wind_vel_z=_zero_wind,
        drone_speed=Float(0.5),
        dt=Float(-0.1),
        steps=5,
        x0=Float(1.0),
        y0=Float(0.0),
        z0=Float(0.0),
    )
    with pytest.raises(ValueError):
        solve(conf_dt)

    # too few steps
    conf_steps = Config(
        wind_vel_x=_zero_wind,
        wind_vel_y=_zero_wind,
        wind_vel_z=_zero_wind,
        drone_speed=Float(0.5),
        dt=Float(0.1),
        steps=1,
        x0=Float(1.0),
        y0=Float(0.0),
        z0=Float(0.0),
    )
    with pytest.raises(ValueError):
        solve(conf_steps)
