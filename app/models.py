from pydantic import BaseModel


class SimulationConfigDto(BaseModel):
    x0: float
    y0: float
    z0: float
    windVelFuncX: str
    windVelFuncY: str
    windVelFuncZ: str
    droneSpeed: float
    steps: int
    timeStep: float


class SimulationResultEntity(BaseModel):
    ts: list[float]
    xs: list[float]
    ys: list[float]
    zs: list[float]
    bxs: list[float]
    bys: list[float]
    bzs: list[float]
    bs: list[float]
