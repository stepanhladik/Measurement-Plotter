from pathlib import Path
import re
import sys
import tkinter as tk
from tkinter import filedialog

import matplotlib.pyplot as plt
import pandas as pd


SUPPORTED_EXTENSIONS = {".csv", ".xlsx", ".xlsm"}
COLORS = ["#2563EB", "#0F9D8A", "#E08B24", "#8B5CF6", "#D84A55", "#1683A8"]


def choose_input_file():
    if len(sys.argv) > 1:
        return Path(sys.argv[1]).expanduser().resolve()

    script_folder = Path(__file__).resolve().parent
    candidates = sorted(
        path
        for path in script_folder.iterdir()
        if path.is_file()
        and path.suffix.lower() in SUPPORTED_EXTENSIONS
        and not path.name.startswith("~$")
    )
    if len(candidates) == 1:
        return candidates[0]

    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    selected = filedialog.askopenfilename(
        title="Select a data file",
        initialdir=str(script_folder),
        filetypes=[
            ("Data files", "*.xlsx *.xlsm *.csv"),
            ("Excel workbooks", "*.xlsx *.xlsm"),
            ("CSV files", "*.csv"),
        ],
    )
    root.destroy()
    return Path(selected) if selected else None


def read_data(path):
    extension = path.suffix.lower()
    if extension == ".csv":
        return pd.read_csv(path)
    if extension in {".xlsx", ".xlsm"}:
        return pd.read_excel(path, sheet_name=0, engine="openpyxl")
    raise ValueError(f"Unsupported file type: {path.suffix}")


def is_time_column(column):
    normalized = re.sub(r"[^a-z0-9]+", "_", str(column).strip().lower()).strip("_")
    return (
        normalized in {"t", "time", "timestamp"}
        or normalized.startswith(("t_", "time_"))
    )


def time_axis_label(column):
    normalized = str(column).strip().lower()
    match = re.search(r"(?:^t|^time)[_\s\[(]*([a-z]+)", normalized)
    units = {
        "ms": "ms",
        "s": "s",
        "sec": "s",
        "seconds": "s",
        "us": "us",
        "ns": "ns",
    }
    if match and match.group(1) in units:
        return f"Time ({units[match.group(1)]})"
    return "Time"


def display_name(column):
    return re.sub(r"\s+", " ", str(column).replace("_", " ")).strip().title()


def plot_data(path):
    data = read_data(path)
    if data.empty or len(data.columns) < 2:
        raise ValueError("The file must contain a time column and at least one signal column.")

    time_columns = [column for column in data.columns if is_time_column(column)]
    time_column = time_columns[0] if time_columns else data.columns[0]
    if not time_columns:
        print(f"No time column name recognized; using first column: {time_column}")

    time_values = pd.to_numeric(data[time_column], errors="coerce")
    signals = []
    skipped = []
    for column in data.columns:
        if column == time_column:
            continue
        values = pd.to_numeric(data[column], errors="coerce")
        valid = time_values.notna() & values.notna()
        if valid.any():
            signals.append((column, time_values[valid], values[valid]))
        else:
            skipped.append(str(column))

    if not signals:
        raise ValueError("No numeric signal columns were found to plot.")

    figure_height = max(4.5, 2.6 * len(signals) + 1.2)
    figure, axes = plt.subplots(
        len(signals),
        1,
        sharex=True,
        figsize=(12, figure_height),
        layout="constrained",
    )
    if len(signals) == 1:
        axes = [axes]

    figure.suptitle("Measurement overview", fontsize=17, fontweight="bold")
    for index, (axis, (column, x_values, y_values)) in enumerate(zip(axes, signals)):
        axis.plot(
            x_values,
            y_values,
            color=COLORS[index % len(COLORS)],
            linewidth=1.35,
            solid_capstyle="round",
        )
        axis.set_ylabel(display_name(column), fontsize=10, labelpad=10)
        axis.grid(axis="y", color="#E7ECF2", linewidth=0.8)
        axis.set_axisbelow(True)
        axis.spines["top"].set_visible(False)
        axis.spines["right"].set_visible(False)
        axis.spines["left"].set_color("#C8D0DA")
        axis.spines["bottom"].set_color("#C8D0DA")
        axis.tick_params(colors="#455468", labelsize=9)

    axes[-1].set_xlabel(time_axis_label(time_column), fontsize=10, labelpad=8)
    axes[0].set_title(
        f"{path.name}  |  {len(data):,} samples",
        loc="right",
        fontsize=9,
        color="#667085",
        pad=7,
    )

    png_path = path.with_name(f"{path.stem}_plots.png")
    pdf_path = path.with_name(f"{path.stem}_plots.pdf")
    figure.savefig(png_path, dpi=220, bbox_inches="tight", facecolor="white")
    figure.savefig(pdf_path, bbox_inches="tight", facecolor="white")

    print(f"Plotted {len(signals)} signals from {path.name}.")
    print(f"PNG: {png_path}")
    print(f"PDF: {pdf_path}")
    if skipped:
        print("Skipped columns with no numeric data: " + ", ".join(skipped))

    plt.show()
    plt.close(figure)


def main():
    path = choose_input_file()
    if path is None:
        print("No file selected.")
        return
    if not path.is_file():
        raise FileNotFoundError(f"Data file not found: {path}")
    plot_data(path)


if __name__ == "__main__":
    main()
