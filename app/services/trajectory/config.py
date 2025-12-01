from dataclasses import dataclass

from app.services.data_pipeline.types import Float, Function


@dataclass(frozen=True)
class Config:
    wind_vel_x: Function
    wind_vel_y: Function
    wind_vel_z: Function
    drone_speed: Float
    dt: Float
    steps: int
    x0: Float
    y0: Float
    z0: Float
    t0: Float = Float(0.0)
    stop_tol: Float = Float(1e-3)
