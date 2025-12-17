import os

import matplotlib.pyplot as plt
import plotly.graph_objects as go
from matplotlib.ticker import MultipleLocator

from app.services.data_pipeline.types import Array


def _resolve_output_path(file_name: str, directory: str) -> str:
    if not file_name or file_name.strip() == "":
        raise ValueError("file_name required")
    if not directory or directory.strip() == "":
        raise ValueError("directory required")

    # Always write under: output/{directory}/...
    base_dir = os.path.join("output", directory)
    os.makedirs(base_dir, exist_ok=True)

    # If user passes a nested relative path, keep it under base_dir
    if os.path.isabs(file_name):
        # Force into output/{directory} even if absolute path is provided
        file_name = os.path.basename(file_name)

    return os.path.join(base_dir, file_name)


def save_2d_plot_as_png(
    xs: Array,
    ys: Array,
    file_name: str,
    directory: str,
    x_min: float | None = None,
    x_max: float | None = None,
    y_min: float | None = None,
    y_max: float | None = None,
    x_label: str | None = None,
    y_label: str | None = None,
):
    if len(xs) != len(ys):
        raise ValueError("xs and ys lengths must match")

    if not file_name.lower().endswith(".png"):
        file_name += ".png"

    path = _resolve_output_path(file_name, directory)

    plt.figure(figsize=(7, 5.6))
    plt.plot(xs, ys, linewidth=2)

    if x_min is not None or x_max is not None:
        plt.xlim(left=x_min, right=x_max)
    if y_min is not None or y_max is not None:
        plt.ylim(bottom=y_min, top=y_max)

    if x_label:
        plt.xlabel(x_label)
    if y_label:
        plt.ylabel(y_label)

    plt.savefig(path, dpi=100, bbox_inches="tight")
    plt.close()


def save_2d_plot_with_three_lines_as_png(
    xs: Array,
    ys1: Array,
    ys2: Array,
    ys3: Array,
    file_name: str,
    directory: str,
    labels: tuple[str, str, str] | None = None,
    x_min: float | None = None,
    x_max: float | None = None,
    y_min: float | None = None,
    y_max: float | None = None,
    x_label: str | None = None,
    y_label: str | None = None,
):
    if not (len(xs) == len(ys1) == len(ys2) == len(ys3)):
        raise ValueError("xs, ys1, ys2, ys3 lengths must match")

    if not file_name.lower().endswith(".png"):
        file_name += ".png"

    path = _resolve_output_path(file_name, directory)

    plt.figure(figsize=(7, 5.6))

    plt.plot(xs, ys1, linewidth=2, label=labels[0] if labels else None)
    plt.plot(xs, ys2, linewidth=2, label=labels[1] if labels else None)
    plt.plot(xs, ys3, linewidth=2, label=labels[2] if labels else None)

    if x_min is not None or x_max is not None:
        plt.xlim(left=x_min, right=x_max)
    if y_min is not None or y_max is not None:
        plt.ylim(bottom=y_min, top=y_max)

    if x_label:
        plt.xlabel(x_label)
    if y_label:
        plt.ylabel(y_label)

    if labels:
        plt.legend()

    plt.savefig(path, dpi=100, bbox_inches="tight")
    plt.close()


def save_3d_plot_as_html(
    xs: Array, ys: Array, zs: Array, file_name: str, directory: str
):
    if not (len(xs) == len(ys) == len(zs)):
        raise ValueError("xs, ys, zs lengths must match")

    if not file_name.lower().endswith(".html"):
        file_name += ".html"

    path = _resolve_output_path(file_name, directory)

    fig = go.Figure(
        data=[
            go.Scatter3d(  # type: ignore
                x=xs, y=ys, z=zs, mode="lines", line=dict(width=4)
            )
        ]  # type: ignore
    )
    fig.update_layout(width=700, height=560)
    fig.write_html(path, include_plotlyjs="cdn")  # type: ignore


def save_interpolated_2d_data(
    ts,
    ts_zeroed,
    bxs,
    bys,
    bzs,
    bx_i,
    by_i,
    bz_i,
    directory: str,
    file_name: str = "interpolated_2d_data.png",
):
    # Save instead of (or in addition to) showing, so it also follows output/{directory}
    if not file_name.lower().endswith(".png"):
        file_name += ".png"
    path = _resolve_output_path(file_name, directory)

    fig, axes = plt.subplots(3, 1, figsize=(10, 8), sharex=True)

    for ax in axes:
        ax.xaxis.set_major_locator(MultipleLocator(1.0))  # grid every 1 second
        ax.grid(True, which="major")

    axes[0].plot(ts_zeroed, bxs, "o", label="actual bx", markersize=4)
    axes[0].plot(ts, bx_i, "-", label="interp bx")
    axes[0].set_ylabel("bx (m/s)")
    axes[0].legend()

    axes[1].plot(ts_zeroed, bys, "o", label="actual by", markersize=4)
    axes[1].plot(ts, by_i, "-", label="interp by")
    axes[1].set_ylabel("by (m/s)")
    axes[1].legend()

    axes[2].plot(ts_zeroed, bzs, "o", label="actual bz", markersize=4)
    axes[2].plot(ts, bz_i, "-", label="interp bz")
    axes[2].set_xlabel("t (s)")
    axes[2].set_ylabel("bz (m/s)")
    axes[2].legend()

    plt.tight_layout()
    plt.savefig(path, dpi=100, bbox_inches="tight")
    plt.close(fig)
