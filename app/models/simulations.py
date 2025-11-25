from pydantic import BaseModel, Field, field_validator, model_validator


class SimulationConfigDto(BaseModel):
    x0: float = Field(ge=-20.0, le=20.0)
    y0: float = Field(ge=-20.0, le=20.0)
    z0: float = Field(ge=-20.0, le=20.0)

    droneSpeed: float = Field(ge=0.0, le=20.0)
    steps: int = Field(ge=100, le=10000)
    timeStep: float = Field(ge=0.001, le=0.5)

    windVelFuncX: str
    windVelFuncY: str
    windVelFuncZ: str

    @field_validator("windVelFuncX", "windVelFuncY", "windVelFuncZ")
    def not_empty(cls, v):
        if not v.strip():
            raise ValueError(f"{v} cannot be empty")
        return v


class SimulationResultEntity(BaseModel):
    ts: list[float]
    xs: list[float]
    ys: list[float]
    zs: list[float]
    bxs: list[float]
    bys: list[float]
    bzs: list[float]
    bs: list[float]

    @field_validator("ts", "xs", "ys", "zs", "bxs", "bys", "bzs", "bs")
    def not_empty(cls, v):
        if len(v) == 0:
            raise ValueError("List cannot be empty")
        return v

    @model_validator(mode="after")
    def validate_lengths(self):
        values = list(self.__dict__.values())
        first_len = len(values[0])

        for name, value in self.__dict__.items():
            if len(value) != first_len:
                raise ValueError(
                    f"All fields must be the same length. '{name}' length does not match."
                )

        return self
