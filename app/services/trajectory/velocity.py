from enum import Enum

import numpy as np

from app.services.data_pipeline.types import Float, Function


class TrigFuncType(Enum):
    SIN = "sin"
    COS = "cos"


def linear(slope: Float, intercept: Float) -> Function:
    return lambda t: slope * t + intercept


def trig(
    amplitude: Float,
    angular_frequency: Float,
    phase_shift: Float,
    vertical_offset: Float,
    trig_func_type: TrigFuncType,
) -> Function:
    if trig_func_type is TrigFuncType.SIN:
        return (
            lambda t: amplitude * np.sin(angular_frequency * t + phase_shift)
            + vertical_offset
        )
    if trig_func_type is TrigFuncType.COS:
        return (
            lambda t: amplitude * np.cos(angular_frequency * t + phase_shift)
            + vertical_offset
        )
    raise ValueError("Invalid TrigFuncType")


def exp(
    amplitude: Float,
    angular_frequency: Float,
    exponential_growth_rate: Float,
    phase_shift: Float,
    vertical_offset: Float,
    trig_func_type: TrigFuncType,
) -> Function:
    if trig_func_type is TrigFuncType.SIN:
        return (
            lambda t: amplitude
            * np.exp(exponential_growth_rate * t)
            * np.sin(angular_frequency * t + phase_shift)
            + vertical_offset
        )
    if trig_func_type is TrigFuncType.COS:
        return (
            lambda t: amplitude
            * np.exp(exponential_growth_rate * t)
            * np.cos(angular_frequency * t + phase_shift)
            + vertical_offset
        )
    raise ValueError("Invalid TrigFuncType")
