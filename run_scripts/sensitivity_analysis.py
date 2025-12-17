import numpy as np

from app.services.data_pipeline.types import Float
from app.services.trajectory import config, plot, solver, velocity

save_directory = "sensitivity_analysis"

t0 = Float(0.0)
dt = Float(0.001)
steps = 1000
ts = np.arange(t0, t0 + dt * steps, dt, dtype=Float)

values = [1, 5, 25]

xss = []
yss = []
zss = []

bxss = []
byss = []
bzss = []
bss = []

for value in values:
    conf = config.Config(
        wind_vel_x=velocity.exp(
            amplitude=Float(value),
            angular_frequency=Float(np.pi / 4),
            exponential_growth_rate=Float(1.0),
            phase_shift=Float(0.0),
            vertical_offset=Float(0.0),
            trig_func_type=velocity.TrigFuncType.SIN,
        ),
        wind_vel_y=lambda t: Float(1.0),
        wind_vel_z=lambda t: Float(1.0),
        drone_speed=Float(1.0),
        dt=dt,
        steps=steps,
        t0=t0,
        x0=Float(5.0),
        y0=Float(5.0),
        z0=Float(5.0),
    )

    (xs, ys, zs), (bxs, bys, bzs) = solver.solve(conf)
    bs = np.sqrt(np.pow(bxs, 2) + np.pow(bys, 2), np.pow(bzs, 2))

    xss.append(xs)
    yss.append(ys)
    zss.append(ys)

    bxss.append(bxs)
    byss.append(bys)
    bzss.append(bzs)
    bss.append(bs)

xs1, xs2, xs3 = xss
ys1, ys2, ys3 = yss
zs1, zs2, zs3 = zss

bxs1, bxs2, bxs3 = bxss
bys1, bys2, bys3 = byss
bzs1, bzs2, bzs3 = bzss
bs1, bs2, bs3 = bss

plot.save_2d_plot_with_three_lines_as_png(
    ts,
    xs1,
    xs2,
    xs3,
    "t_vs_x",
    directory=save_directory,
    x_label="t (s)",
    y_label="x (m)",
)
plot.save_2d_plot_with_three_lines_as_png(
    ts,
    ys1,
    ys2,
    ys3,
    "t_vs_y",
    directory=save_directory,
    x_label="t (s)",
    y_label="y (m)",
)
plot.save_2d_plot_with_three_lines_as_png(
    ts,
    zs1,
    zs2,
    zs3,
    "t_vs_z",
    directory=save_directory,
    x_label="t (s)",
    y_label="z (m)",
)
plot.save_2d_plot_with_three_lines_as_png(
    ts,
    bxs1,
    bxs2,
    bxs3,
    "t_vs_bx",
    directory=save_directory,
    x_label="t (s)",
    y_label="bx (m/s)",
)
plot.save_2d_plot_with_three_lines_as_png(
    ts,
    bys1,
    bys2,
    bys3,
    "t_vs_by",
    directory=save_directory,
    x_label="t (s)",
    y_label="by (m/s)",
)
plot.save_2d_plot_with_three_lines_as_png(
    ts,
    bzs1,
    bzs2,
    bzs3,
    "t_vs_bz",
    directory=save_directory,
    x_label="t (s)",
    y_label="bz (m/s)",
)
plot.save_2d_plot_with_three_lines_as_png(
    ts,
    bs1,
    bs2,
    bs3,
    "t_vs_b",
    directory=save_directory,
    x_label="t (s)",
    y_label="b (m/s)",
)
