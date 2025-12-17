import numpy as np

from app.services.data_pipeline.types import Float
from app.services.trajectory import config, plot, solver, velocity

save_directory = "example_run"

t0 = Float(0.0)
dt = Float(0.001)
steps = 2000
ts = np.arange(t0, t0 + dt * steps, dt, dtype=Float)

conf = config.Config(
    wind_vel_x=velocity.linear(slope=Float(2.0), intercept=Float(0.0)),
    wind_vel_y=velocity.linear(slope=Float(2.0), intercept=Float(0.0)),
    wind_vel_z=velocity.linear(slope=Float(2.0), intercept=Float(0.0)),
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

plot.save_3d_plot_as_html(xs, ys, zs, directory=save_directory, file_name="trajectory")
plot.save_2d_plot_as_png(xs, ys, directory=save_directory, file_name="x_vs_y")
plot.save_2d_plot_as_png(ts, xs, directory=save_directory, file_name="t_vs_x")
plot.save_2d_plot_as_png(ts, ys, directory=save_directory, file_name="t_vs_y")
plot.save_2d_plot_as_png(ts, zs, directory=save_directory, file_name="t_vs_z")
plot.save_2d_plot_as_png(ts, bxs, directory=save_directory, file_name="t_vs_bx")
plot.save_2d_plot_as_png(ts, bys, directory=save_directory, file_name="t_vs_by")
plot.save_2d_plot_as_png(ts, bzs, directory=save_directory, file_name="t_vs_bz")
plot.save_2d_plot_as_png(ts, bs, directory=save_directory, file_name="t_vs_b")
