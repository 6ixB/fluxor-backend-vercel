import numpy as np

from app.services.data_pipeline import dataset_loader, interpolation
from app.services.data_pipeline.dataset_loader import DatasetLoaderOptions
from app.services.data_pipeline.types import Float
from app.services.trajectory import config, plot, solver

save_directory = "real_data_simulation"

_ts, bxs, bys, bzs = dataset_loader.load_dataset(
    DatasetLoaderOptions(
        input_path="./app/services/data_pipeline/datasets/pcapsIsfs1s/isfs_1Hz_20101110.nc",
        station_index=2,
        start_time=80600,
        end_time=80620,
    )
)

t0 = _ts[0]
ts_zeroed = _ts - t0

t0 = Float(0.0)
dt = Float(0.001)
steps = 20000
ts = np.arange(t0, t0 + dt * steps, dt, dtype=Float)

# Linear Regression Interpolation Case

wind_vel_x_interp = interpolation.linear(ts_zeroed, bxs)
wind_vel_y_interp = interpolation.linear(ts_zeroed, bys)
wind_vel_z_interp = interpolation.linear(ts_zeroed, bzs)

# Polynomial Interpolation Case

# polnomial_order = 20
# wind_vel_x_interp = interpolation.polynomial(ts_zeroed, bxs, order=polnomial_order)
# wind_vel_y_interp = interpolation.polynomial(ts_zeroed, bys, order=polnomial_order)
# wind_vel_z_interp = interpolation.polynomial(ts_zeroed, bzs, order=polnomial_order)

bx_i = np.array([wind_vel_x_interp(Float(t)) for t in ts], dtype=Float)
by_i = np.array([wind_vel_y_interp(Float(t)) for t in ts], dtype=Float)
bz_i = np.array([wind_vel_z_interp(Float(t)) for t in ts], dtype=Float)

plot.save_interpolated_2d_data(
    ts, ts_zeroed, bxs, bys, bzs, bx_i, by_i, bz_i, directory=save_directory
)

# Linear Regression Interpolation Case

conf = config.Config(
    wind_vel_x=wind_vel_x_interp,
    wind_vel_y=wind_vel_y_interp,
    wind_vel_z=wind_vel_z_interp,
    drone_speed=Float(3.0),
    dt=dt,
    steps=steps,
    t0=t0,
    x0=Float(5.0),
    y0=Float(5.0),
    z0=Float(5.0),
)

# Polynomial Interpolation Case

# conf = config.Config(
#     wind_vel_x=wind_vel_x_interp,
#     wind_vel_y=wind_vel_y_interp,
#     wind_vel_z=wind_vel_z_interp,
#     drone_speed=Float(1.0),
#     dt=dt,
#     steps=steps,
#     t0=t0,
#     x0=Float(5.0),
#     y0=Float(5.0),
#     z0=Float(5.0),
# )

(xs, ys, zs), (bxs, bys, bzs) = solver.solve(conf)
bs = np.sqrt(
    np.pow(bxs, 2, dtype=Float)
    + np.pow(bys, 2, dtype=Float)
    + np.pow(bzs, 2, dtype=Float),
    dtype=Float,
)


plot.save_3d_plot_as_html(
    xs,
    ys,
    zs,
    "drone_trajectory",
    directory=save_directory,
)
plot.save_2d_plot_as_png(
    ts, xs, "t_vs_x", directory=save_directory, x_label="t (s)", y_label="x (m)"
)
plot.save_2d_plot_as_png(
    ts, ys, "t_vs_y", directory=save_directory, x_label="t (s)", y_label="y (m)"
)
plot.save_2d_plot_as_png(
    ts, zs, "t_vs_z", directory=save_directory, x_label="t (s)", y_label="z (m)"
)
plot.save_2d_plot_as_png(
    ts, bxs, "t_vs_bx", directory=save_directory, x_label="t (s)", y_label="bx (m/s)"
)
plot.save_2d_plot_as_png(
    ts, bys, "t_vs_by", directory=save_directory, x_label="t (s)", y_label="by (m/s)"
)
plot.save_2d_plot_as_png(
    ts, bzs, "t_vs_bz", directory=save_directory, x_label="t (s)", y_label="bz (m/s)"
)
plot.save_2d_plot_as_png(
    ts, bs, "t_vs_b", directory=save_directory, x_label="t (s)", y_label="b (m/s)"
)
