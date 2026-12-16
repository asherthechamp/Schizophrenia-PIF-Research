#!/usr/bin/env python3

import csv
import glob
import json
from pathlib import Path

import nibabel as nib
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent

with (ROOT / "config/pif_month1_config.json").open() as f:
    config = json.load(f)

DATASET = Path(config["dataset"]["local_path"])
OUTPUT = ROOT / "results/qc"
FIGURES = ROOT / "figures"

OUTPUT.mkdir(parents=True, exist_ok=True)
FIGURES.mkdir(parents=True, exist_ok=True)

participants = (
    config["pilot"]["CONTROL"] + config["pilot"]["SCHZ"]
)

summary_rows = []
temporal_rows = []
missing = []

for subject in participants:
    pattern = str(
        DATASET / subject / "**" /
        f"{subject}_task-rest_bold.nii.gz"
    )
    matches = glob.glob(pattern, recursive=True)

    if len(matches) != 1:
        missing.append({
            "participant": subject,
            "matches_found": len(matches)
        })
        print(f"SKIPPED {subject}: found {len(matches)} files")
        continue

    image = nib.load(matches[0])
    data = image.get_fdata(dtype=np.float32)

    if data.ndim != 4 or not np.isfinite(data).all():
        missing.append({
            "participant": subject,
            "matches_found": 1
        })
        print(f"SKIPPED {subject}: invalid image data")
        continue

    medians, p10s, p90s = [], [], []
    means, counts, zero_percentages = [], [], []

    for t in range(data.shape[3]):
        volume = data[..., t]
        nonzero = volume[volume != 0]

        medians.append(float(np.median(nonzero)))
        p10s.append(float(np.percentile(nonzero, 10)))
        p90s.append(float(np.percentile(nonzero, 90)))
        means.append(float(np.mean(volume)))
        counts.append(int(nonzero.size))
        zero_percentages.append(
            float(100 * (volume == 0).sum() / volume.size)
        )

    medians = np.asarray(medians)
    p10s = np.asarray(p10s)
    p90s = np.asarray(p90s)
    means = np.asarray(means)
    counts = np.asarray(counts)
    zero_percentages = np.asarray(zero_percentages)

    median_changes = np.diff(medians)
    p90_changes = np.diff(p90s)

    summary_rows.append({
        "participant": subject,
        "volumes": data.shape[3],
        "median_intensity": np.median(medians),
        "mean_intensity": np.mean(means),
        "p10_median": np.median(p10s),
        "p90_median": np.median(p90s),
        "nonzero_count_min": counts.min(),
        "nonzero_count_max": counts.max(),
        "zero_percentage_median": np.median(zero_percentages),
        "largest_abs_median_change": np.max(np.abs(median_changes)),
        "largest_abs_p90_change": np.max(np.abs(p90_changes))
    })

    for t in range(data.shape[3]):
        temporal_rows.append({
            "participant": subject,
            "volume": t + 1,
            "mean_intensity": means[t],
            "median_intensity": medians[t],
            "p10": p10s[t],
            "p90": p90s[t],
            "nonzero_voxels": counts[t],
            "zero_percentage": zero_percentages[t]
        })

    fig, axes = plt.subplots(3, 1, figsize=(11, 9), sharex=True)
    volumes = np.arange(1, data.shape[3] + 1)

    axes[0].plot(volumes, means)
    axes[0].set_ylabel("Mean")

    axes[1].plot(volumes, medians)
    axes[1].set_ylabel("Median")

    axes[2].plot(volumes, p90s)
    axes[2].set_ylabel("90th percentile")
    axes[2].set_xlabel("Volume")

    fig.suptitle(f"{subject}: whole-image intensity QC")
    for ax in axes:
        ax.grid(True, alpha=0.3)

    fig.tight_layout()
    fig.savefig(
        FIGURES / f"{subject}_pilot_intensity_qc.png",
        dpi=150
    )
    plt.close(fig)

    print(f"Completed: {subject}")

def write_tsv(path, rows):
    if not rows:
        return

    with path.open("w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=list(rows[0].keys()),
            dialect="excel-tab"
        )
        writer.writeheader()
        writer.writerows(rows)


write_tsv(OUTPUT / "pilot_intensity_summary.tsv", summary_rows)
write_tsv(OUTPUT / "pilot_intensity_timeseries.tsv", temporal_rows)

missing_path = OUTPUT / "pilot_intensity_missing.tsv"
with missing_path.open("w", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=["participant", "matches_found"],
        dialect="excel-tab"
    )
    writer.writeheader()
    writer.writerows(missing)

print("\n===== PILOT QC SUMMARY =====")
print("Participants analyzed:", len(summary_rows))
print("Participants skipped:", len(missing))
print("Summary:", OUTPUT / "pilot_intensity_summary.tsv")
print("Time series:", OUTPUT / "pilot_intensity_timeseries.tsv")
print("Missing files:", OUTPUT / "pilot_intensity_missing.tsv")
print("Figures:", FIGURES)
