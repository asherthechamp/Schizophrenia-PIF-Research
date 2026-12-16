import csv
import math
from pathlib import Path
from statistics import mean, median, stdev

import matplotlib.pyplot as plt

BASE = Path("data/processed/fmriprep_confounds")
OUT = Path("results/qc")
FIG = Path("figures")

OUT.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

subjects = {
    "sub-10159": "CONTROL",
    "sub-10171": "CONTROL",
    "sub-10189": "CONTROL",
    "sub-10206": "CONTROL",
    "sub-10217": "CONTROL",
    "sub-50004": "SCHZ",
    "sub-50005": "SCHZ",
    "sub-50006": "SCHZ",
    "sub-50007": "SCHZ",
    "sub-50008": "SCHZ",
}

thresholds = [0.2, 0.3, 0.5]
translations = ["X", "Y", "Z"]
rotations = ["RotX", "RotY", "RotZ"]

def percentile(values, p):
    values = sorted(values)
    position = (len(values) - 1) * p / 100
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return values[lower]
    return (
        values[lower] * (upper - position)
        + values[upper] * (position - lower)
    )

def numeric_values(rows, column):
    result = []
    for row in rows:
        try:
            value = float(row[column])
            if math.isfinite(value):
                result.append(value)
        except (ValueError, TypeError, KeyError):
            pass
    return result

summary = []
timeseries = []
plot_data = []

for subject, group in subjects.items():
    path = BASE / f"{subject}_task-rest_bold_confounds.tsv"

    with path.open(newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))

    fd = numeric_values(rows, "FramewiseDisplacement")

    if len(rows) != 152 or len(fd) != 151:
        raise ValueError(
            f"{subject}: expected 152 rows and 151 valid FD values; "
            f"found {len(rows)} rows and {len(fd)} FD values."
        )

    record = {
        "subject": subject,
        "group": group,
        "volumes": len(rows),
        "valid_fd": len(fd),
        "missing_fd": len(rows) - len(fd),
        "mean_fd_mm": mean(fd),
        "median_fd_mm": median(fd),
        "sd_fd_mm": stdev(fd),
        "p95_fd_mm": percentile(fd, 95),
        "maximum_fd_mm": max(fd),
    }

    for threshold in thresholds:
        count = sum(value > threshold for value in fd)
        record[f"count_fd_gt_{threshold}mm"] = count
        record[f"percent_fd_gt_{threshold}mm"] = (
            100 * count / len(fd)
        )

    for column in translations + rotations:
        values = numeric_values(rows, column)
        if len(values) != len(rows):
            raise ValueError(
                f"{subject}: invalid values in {column}"
            )
        record[f"mean_abs_{column}"] = mean(
            abs(value) for value in values
        )
        record[f"max_abs_{column}"] = max(
            abs(value) for value in values
        )

    summary.append(record)

    subject_fd = []
    for volume, row in enumerate(rows):
        try:
            value = float(row["FramewiseDisplacement"])
            if not math.isfinite(value):
                value = None
        except (ValueError, TypeError):
            value = None

        timeseries.append({
            "subject": subject,
            "group": group,
            "volume": volume,
            "fd_mm": value if value is not None else "",
        })
        subject_fd.append(value)

    plot_data.append((subject, group, subject_fd))

# Write participant-level summary.
summary_path = OUT / "pilot_motion_summary.tsv"
with summary_path.open("w", newline="") as f:
    writer = csv.DictWriter(
        f, fieldnames=list(summary[0].keys()),
        delimiter="\t"
    )
    writer.writeheader()
    writer.writerows(summary)

# Write volume-level observations.
timeseries_path = OUT / "pilot_motion_timeseries.tsv"
with timeseries_path.open("w", newline="") as f:
    writer = csv.DictWriter(
        f, fieldnames=["subject", "group", "volume", "fd_mm"],
        delimiter="\t"
    )
    writer.writeheader()
    writer.writerows(timeseries)

# Plot all ten FD time series.
fig, axes = plt.subplots(5, 2, figsize=(14, 17), sharex=True)
axes = axes.flatten()

for ax, (subject, group, values) in zip(axes, plot_data):
    x = [
        i for i, value in enumerate(values)
        if value is not None
    ]
    y = [
        value for value in values
        if value is not None
    ]

    ax.plot(x, y, linewidth=0.9)
    for threshold in thresholds:
        ax.axhline(
            threshold, linestyle="--",
            linewidth=0.8, alpha=0.65
        )

    ax.set_title(f"{subject} ({group})")
    ax.set_ylabel("FD (mm)")
    ax.grid(True, alpha=0.2)

axes[-1].set_xlabel("Volume index")
axes[-2].set_xlabel("Volume index")
fig.suptitle(
    "Pilot resting-state framewise displacement",
    fontsize=15
)
fig.tight_layout(rect=[0, 0, 1, 0.98])

figure_path = FIG / "pilot_fd_timeseries.png"
fig.savefig(figure_path, dpi=180)
plt.close(fig)

print("Pilot motion-QC analysis completed.")
print("Participants:", len(summary))
print("Volume observations:", len(timeseries))
print("Valid FD observations:", sum(
    row["fd_mm"] != "" for row in timeseries
))
print("Missing FD observations:", sum(
    row["fd_mm"] == "" for row in timeseries
))
print("\nOutputs:")
print(summary_path)
print(timeseries_path)
print(figure_path)

print("\nParticipant mean FD (mm):")
for row in summary:
    print(
        row["subject"],
        row["group"],
        f'{row["mean_fd_mm"]:.4f}'
    )
