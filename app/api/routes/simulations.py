from numbers import Number

import numpy as np
from fastapi import APIRouter, HTTPException

from app.models.simulations import SimulationConfigDto, SimulationResultEntity
from app.services.data_pipeline.types import Float
from app.services.expression_parser.parser import compile_safe_expr, make_numeric_f
from app.services.trajectory import config, solver

router = APIRouter(prefix="/simulations", tags=["simulations"])


@router.post("/run", response_model=SimulationResultEntity)
async def run_simulation(
    simulationConfigDto: SimulationConfigDto,
) -> SimulationResultEntity:
    """
    Run simulation based on sent simulation config.
    """
    wind_vel_func_x = simulationConfigDto.windVelFuncX
    wind_vel_func_y = simulationConfigDto.windVelFuncY
    wind_vel_func_z = simulationConfigDto.windVelFuncZ

    try:
        vel_func_codeobj_x = compile_safe_expr(wind_vel_func_x)
        vel_func_codeobj_y = compile_safe_expr(wind_vel_func_y)
        vel_func_codeobj_z = compile_safe_expr(wind_vel_func_z)

        vel_func_x = make_numeric_f(vel_func_codeobj_x)
        vel_func_y = make_numeric_f(vel_func_codeobj_y)
        vel_func_z = make_numeric_f(vel_func_codeobj_z)

        for name, func in {
            "windVelFuncX": vel_func_x,
            "windVelFuncY": vel_func_y,
            "windVelFuncZ": vel_func_z,
        }.items():
            v = func(Float(0.0))

            if not isinstance(v, Number):
                raise ValueError(f"{name} must evaluate to a numeric value.")

            if not np.isfinite(v):
                raise ValueError(f"{name} evaluates to non-finite result (nan/inf).")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    t0 = Float(0.0)
    dt = Float(simulationConfigDto.timeStep)
    steps = simulationConfigDto.steps
    ts = np.arange(t0, t0 + dt * steps, dt, dtype=Float)

    conf = config.Config(
        wind_vel_x=vel_func_x,
        wind_vel_y=vel_func_y,
        wind_vel_z=vel_func_z,
        drone_speed=Float(simulationConfigDto.droneSpeed),
        dt=dt,
        steps=steps,
        t0=t0,
        x0=Float(simulationConfigDto.x0),
        y0=Float(simulationConfigDto.y0),
        z0=Float(simulationConfigDto.z0),
    )

    (xs, ys, zs), (bxs, bys, bzs) = solver.solve(conf)
    bs = np.sqrt(
        np.pow(bxs, 2, dtype=Float)
        + np.pow(bys, 2, dtype=Float)
        + np.pow(bzs, 2, dtype=Float),
        dtype=Float,
    )

    simulation_result = SimulationResultEntity(
        ts=ts.astype(float).tolist(),
        xs=xs.astype(float).tolist(),
        ys=ys.astype(float).tolist(),
        zs=zs.astype(float).tolist(),
        bxs=bxs.astype(float).tolist(),
        bys=bys.astype(float).tolist(),
        bzs=bzs.astype(float).tolist(),
        bs=bs.astype(float).tolist(),
    )

    return simulation_result
