import numpy as np

from app.services.data_pipeline.types import Float
from app.services.trajectory import config, plot, solver, velocity

save_directory = "model_validation"

t0 = Float(0.0)
dt = Float(0.001)
steps = 10000
ts = np.arange(t0, t0 + dt * steps, dt, dtype=Float)

# Linear Case

# conf = config.Config(
#     wind_vel_x=velocity.linear(slope=Float(2.0), intercept=Float(0.0)),
#     wind_vel_y=velocity.linear(slope=Float(2.0), intercept=Float(0.0)),
#     wind_vel_z=lambda t: Float(0.0),
#     drone_speed=Float(3.0),
#     dt=dt,
#     steps=steps,
#     t0=t0,
#     x0=Float(5.0),
#     y0=Float(0.0),
#     z0=Float(0.0),
# )

# Exponential Sinusoid Case

conf = config.Config(
    wind_vel_x=velocity.exp(
        amplitude=Float(2.0),
        angular_frequency=Float(np.pi / 2),
        exponential_growth_rate=Float(-0.5),
        phase_shift=Float(0.0),
        vertical_offset=Float(0.0),
        trig_func_type=velocity.TrigFuncType.COS,
    ),
    wind_vel_y=velocity.exp(
        amplitude=Float(2.0),
        angular_frequency=Float(np.pi / 3),
        exponential_growth_rate=Float(-1),
        phase_shift=Float(0.0),
        vertical_offset=Float(0.0),
        trig_func_type=velocity.TrigFuncType.SIN,
    ),
    wind_vel_z=lambda t: Float(0.0),
    drone_speed=Float(3.0),
    dt=dt,
    steps=steps,
    t0=t0,
    x0=Float(5.0),
    y0=Float(0.0),
    z0=Float(0.0),
)


(xs, ys, zs), (bxs, bys, bzs) = solver.solve(conf)
bs = np.sqrt(
    np.pow(bxs, 2, dtype=Float)
    + np.pow(bys, 2, dtype=Float)
    + np.pow(bzs, 2, dtype=Float),
    dtype=Float,
)


# Linear Case

# plot.save_2d_plot_as_png(
#     xs,
#     ys,
#     "x_vs_y",
#     directory=save_directory,
#     x_label="x (m)",
#     y_label="y (m)",
#     x_min=2.5,
#     x_max=5,
#     y_min=0,
#     y_max=2.5,
# )

# Exponential Sinusoid Case
plot.save_2d_plot_as_png(
    xs,
    ys,
    "x_vs_y",
    directory=save_directory,
    x_label="x (m)",
    y_label="y (m)",
    x_min=0,
    x_max=5,
    y_min=0,
    y_max=0.45,
)
