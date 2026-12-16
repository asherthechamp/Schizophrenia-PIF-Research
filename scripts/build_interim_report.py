import csv
import json
import sys
from pathlib import Path
from datetime import datetime

import reportlab
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    Image, PageBreak, KeepTogether
)

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config/pif_month1_config.json"
SUMMARY = ROOT / "results/qc/pilot_intensity_summary.tsv"
MISSING = ROOT / "results/qc/pilot_intensity_missing.tsv"
FIGURES = ROOT / "figures"
OUTPUT_DIR = ROOT / "reports/interim"
OUTPUT = OUTPUT_DIR / "PIF_Month1_Interim_Exploratory_Report.pdf"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def read_tsv(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, dialect="excel-tab"))

with CONFIG.open(encoding="utf-8") as f:
    config = json.load(f)

summary = read_tsv(SUMMARY)
missing = read_tsv(MISSING)
figure_paths = sorted(FIGURES.glob("*_pilot_intensity_qc.png"))

assert len(summary) == 10, "Expected 10 pilot participants."
assert len(figure_paths) == 10, "Expected 10 participant figures."
assert len(missing) == 0, "Unexpected missing-data records."

pilot = config["pilot"]
acquisition = config["resting_state_acquisition"]
dataset = config["dataset"]
cohort = config["primary_cohort"]

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="ReportTitle",
    parent=styles["Title"],
    fontSize=23,
    leading=29,
    alignment=TA_CENTER,
    spaceAfter=14
))
styles.add(ParagraphStyle(
    name="Subtitle",
    parent=styles["Normal"],
    fontSize=12,
    leading=17,
    alignment=TA_CENTER,
    textColor=colors.HexColor("#40566F"),
    spaceAfter=18
))
styles.add(ParagraphStyle(
    name="Section",
    parent=styles["Heading1"],
    fontSize=16,
    leading=20,
    spaceBefore=12,
    spaceAfter=8
))
styles.add(ParagraphStyle(
    name="Subsection",
    parent=styles["Heading2"],
    fontSize=11,
    leading=14,
    spaceBefore=8,
    spaceAfter=5
))
styles.add(ParagraphStyle(
    name="SmallText",
    parent=styles["BodyText"],
    fontSize=8,
    leading=11
))
styles.add(ParagraphStyle(
    name="FigureCaption",
    parent=styles["Normal"],
    fontSize=8,
    leading=11,
    alignment=TA_CENTER,
    textColor=colors.HexColor("#40566F")
))

def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(0.65 * inch, 0.38 * inch,
                      "PIF Month 1 - Interim Exploratory Report")
    canvas.drawRightString(7.85 * inch, 0.38 * inch,
                           f"Page {doc.page}")
    canvas.restoreState()

doc = SimpleDocTemplate(
    str(OUTPUT),
    pagesize=A4,
    rightMargin=0.62 * inch,
    leftMargin=0.62 * inch,
    topMargin=0.65 * inch,
    bottomMargin=0.65 * inch,
    title="PIF Month 1 Interim Exploratory Report",
    author="Precision Instability Framework Research Project"
)

story = []

# --------------------------------------------------
# Cover and abstract
# --------------------------------------------------

story.append(Spacer(1, 0.65 * inch))
story.append(Paragraph(
    "PRECISION INSTABILITY FRAMEWORK",
    styles["ReportTitle"]
))
story.append(Paragraph(
    "Month 1 - Resting-State fMRI",
    styles["Subtitle"]
))
story.append(Spacer(1, 0.25 * inch))
story.append(Paragraph(
    "INTERIM EXPLORATORY REPORT",
    ParagraphStyle(
        "CoverLabel",
        parent=styles["Heading2"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#8B4513"),
        fontSize=15
    )
))
story.append(Spacer(1, 0.2 * inch))
story.append(Paragraph(
    "Pilot whole-image intensity quality-control analysis",
    ParagraphStyle(
        "CoverDescription",
        parent=styles["Normal"],
        alignment=TA_CENTER,
        fontSize=12
    )
))
story.append(Spacer(1, 0.5 * inch))

report_date = datetime.now().strftime("%Y-%m-%d")
cover_data = [
    ["Report date", report_date],
    ["Dataset", dataset["name"]],
    ["Dataset identifier", dataset["identifier"]],
    ["Dataset version", dataset["version"]],
    ["Pilot participants", str(pilot["total_participants"])],
    ["Primary cohort", str(cohort["total_participants"])],
    ["QC status", "Exploratory intensity QC completed"],
]
cover_table = Table(cover_data, colWidths=[1.8 * inch, 4.6 * inch])
cover_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E9EEF4")),
    ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#263746")),
    ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
    ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
    ("FONTSIZE", (0, 0), (-1, -1), 9),
    ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
    ("PADDING", (0, 0), (-1, -1), 8),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
]))
story.append(cover_table)
story.append(Spacer(1, 0.35 * inch))

story.append(Paragraph("Abstract", styles["Section"]))
story.append(Paragraph(
    "This interim report documents the first exploratory quality-control "
    "stage of the Month 1 resting-state fMRI project within the Precision "
    "Instability Framework (PIF). Whole-image intensity statistics were "
    "calculated across all available resting-state volumes for ten pilot "
    "participants: five CONTROL and five SCHZ. The analysis generated "
    "participant-level summaries, volume-level measurements, and ten "
    "individual QC figures. All ten participants were processed, with "
    "no missing-data records in this pilot run. These measurements are "
    "descriptive whole-image intensity checks. They do not constitute "
    "motion estimation, validated brain masking, preprocessing, or "
    "functional-connectivity analysis.",
    styles["BodyText"]
))
story.append(Spacer(1, 8))
story.append(Paragraph(
    "Report scope: This is an interim technical and exploratory report, "
    "not a completed scientific paper and not evidence for or against "
    "the PIF hypothesis.",
    styles["SmallText"]
))
story.append(PageBreak())

# --------------------------------------------------
# Dataset and cohort
# --------------------------------------------------

story.append(Paragraph("1. Dataset and study cohort", styles["Section"]))
story.append(Paragraph(
    f"The dataset is the {dataset['name']} "
    f"(OpenNeuro {dataset['identifier']}, version {dataset['version']}). "
    f"Dataset DOI: {dataset['doi']}.",
    styles["BodyText"]
))
story.append(Spacer(1, 6))
story.append(Paragraph(
    f"The configured primary cohort contains {cohort['total_participants']} "
    f"participants: {cohort['CONTROL']} CONTROL and {cohort['SCHZ']} SCHZ. "
    f"The current pilot contains {pilot['total_participants']} participants, "
    f"with five participants in each group.",
    styles["BodyText"]
))

cohort_table = [
    ["Group", "Primary cohort", "Pilot"],
    ["CONTROL", str(cohort["CONTROL"]), str(len(pilot["CONTROL"]))],
    ["SCHZ", str(cohort["SCHZ"]), str(len(pilot["SCHZ"]))],
    ["Total", str(cohort["total_participants"]),
     str(pilot["total_participants"])]
]
t = Table(cohort_table, colWidths=[2.1 * inch, 2.1 * inch, 2.1 * inch])
t.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCE6F1")),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
    ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
    ("PADDING", (0, 0), (-1, -1), 7),
]))
story.append(Spacer(1, 8))
story.append(t)

story.append(Paragraph("2. Resting-state acquisition", styles["Section"]))
story.append(Paragraph(
    f"Each pilot resting-state BOLD image contains "
    f"{acquisition['volumes']} volumes, with a repetition time (TR) of "
    f"{acquisition['repetition_time_seconds']} seconds and a nominal "
    f"duration of {acquisition['duration_seconds']} seconds. "
    f"The voxel dimensions are {acquisition['voxel_size_mm']} mm.",
    styles["BodyText"]
))
story.append(Paragraph(
    "The previously documented acquisition inventory describes "
    "34 slices and a 3T TrioTim scanner. Acquisition metadata and "
    "image headers should be checked again during formal preprocessing.",
    styles["SmallText"]
))

# --------------------------------------------------
# Methods
# --------------------------------------------------

story.append(Paragraph("3. QC methods", styles["Section"]))
story.append(Paragraph(
    "The pilot intensity script loaded the resting-state BOLD image for "
    "each configured participant and examined all volumes. For each "
    "volume, it calculated whole-image mean intensity, median intensity "
    "among nonzero voxels, the 10th and 90th percentiles among nonzero "
    "voxels, nonzero voxel count, and percentage of zero-valued voxels.",
    styles["BodyText"]
))
story.append(Spacer(1, 6))
story.append(Paragraph(
    "Participant-level summaries include median intensity, mean "
    "intensity, median volume-level P10 and P90 values, minimum and "
    "maximum nonzero voxel counts, median zero percentage, and the "
    "largest absolute consecutive-volume changes in median and P90 "
    "intensity.",
    styles["BodyText"]
))
story.append(Spacer(1, 6))
story.append(Paragraph(
    "Important methodological qualification: these calculations use "
    "the whole image rather than a validated brain mask. They are "
    "descriptive intensity measurements and cannot independently "
    "identify head motion, physiological noise, scanner artifacts, "
    "or neural activity.",
    styles["BodyText"]
))

# --------------------------------------------------
# Results table
# --------------------------------------------------

story.append(Paragraph("4. Pilot QC results", styles["Section"]))
story.append(Paragraph(
    f"All {len(summary)} configured participants were processed, "
    f"with {len(missing)} missing-data records. Each participant "
    f"contributed {acquisition['volumes']} volumes, giving "
    f"{len(summary) * acquisition['volumes']} volume-level observations.",
    styles["BodyText"]
))
story.append(Spacer(1, 8))

headers = [
    "Participant", "Volumes", "Median", "Mean",
    "P10", "P90", "Max |dMedian|", "Max |dP90|"
]
table_data = [headers]

for row in summary:
    table_data.append([
        row["participant"],
        row["volumes"],
        f'{float(row["median_intensity"]):.1f}',
        f'{float(row["mean_intensity"]):.1f}',
        f'{float(row["p10_median"]):.1f}',
        f'{float(row["p90_median"]):.1f}',
        f'{float(row["largest_abs_median_change"]):.1f}',
        f'{float(row["largest_abs_p90_change"]):.1f}',
    ])

results_table = Table(
    table_data,
    repeatRows=1,
    colWidths=[
        0.92 * inch, 0.48 * inch, 0.55 * inch, 0.55 * inch,
        0.48 * inch, 0.48 * inch, 0.82 * inch, 0.78 * inch
    ]
)
results_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCE6F1")),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("FONTSIZE", (0, 0), (-1, -1), 6.5),
    ("GRID", (0, 0), (-1, -1), 0.35, colors.grey),
    ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
    ("PADDING", (0, 0), (-1, -1), 4),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
]))
story.append(results_table)
story.append(Spacer(1, 8))
story.append(Paragraph(
    "P10 and P90 columns are the medians across volumes of the "
    "respective nonzero-voxel percentiles. Max change columns represent "
    "the largest absolute change between consecutive volumes. "
    "Intensity values are in the original image scale and are not "
    "standardized across participants.",
    styles["SmallText"]
))

# --------------------------------------------------
# Figures
# --------------------------------------------------

story.append(PageBreak())
story.append(Paragraph("5. Participant QC figures", styles["Section"]))
story.append(Paragraph(
    "Each figure displays the whole-image intensity time series for "
    "one participant. These plots are retained as exploratory visual "
    "QC records and should not be interpreted as brain-only signals.",
    styles["BodyText"]
))
story.append(Spacer(1, 10))

for index, image_path in enumerate(figure_paths):
    participant = image_path.name.split("_")[0]
    block = [
        Paragraph(
            f"Participant {participant}",
            styles["Subsection"]
        ),
        Image(
            str(image_path),
            width=6.5 * inch,
            height=3.05 * inch,
            kind="proportional"
        ),
        Paragraph(
            "Figure: Whole-image intensity QC across resting-state volumes.",
            styles["FigureCaption"]
        ),
        Spacer(1, 8)
    ]
    story.append(KeepTogether(block))

    if index % 2 == 1 and index != len(figure_paths) - 1:
        story.append(PageBreak())

# --------------------------------------------------
# Interpretation and limitations
# --------------------------------------------------

story.append(PageBreak())
story.append(Paragraph("6. Interpretation and limitations", styles["Section"]))
story.append(Paragraph(
    "The present analysis establishes that the ten pilot images could "
    "be loaded and summarized by the intensity QC script. It provides "
    "a reproducible descriptive record of image intensity across "
    "volumes. Differences in raw intensity summaries between "
    "participants should not be interpreted as group differences "
    "without investigating acquisition, scaling, scanner, and "
    "preprocessing effects.",
    styles["BodyText"]
))
story.append(Spacer(1, 8))
story.append(Paragraph(
    "The intensity measurements do not directly measure precision, "
    "confidence, neural variability, or functional connectivity. "
    "They therefore cannot establish support for or against the "
    "Precision Instability Framework.",
    styles["BodyText"]
))

story.append(Paragraph("7. Known limitations", styles["Section"]))
limitations = [
    "Whole-image statistics are not restricted to brain tissue.",
    "No validated brain mask has yet been established for this pipeline.",
    "No motion correction or quantitative framewise displacement analysis has been completed.",
    "Physiological noise has not been modeled or removed.",
    "No validated spatial normalization or atlas-based extraction has been completed.",
    "The pilot contains only ten participants and is not powered for definitive group inference.",
    "Raw intensity differences may reflect acquisition and image-scaling differences.",
    "The pilot QC plots are not grounds for participant exclusion."
]
for item in limitations:
    story.append(Paragraph("- " + item, styles["BodyText"]))
    story.append(Spacer(1, 3))

story.append(Paragraph("8. Earlier exploratory registration and masks", styles["Section"]))
story.append(Paragraph(
    "Earlier work explored candidate T1 and BOLD masks and a rigid "
    "T1-to-BOLD registration for one participant. Those masks included "
    "non-brain regions and were not validated as anatomical brain masks. "
    "The registration optimizer's improvement in its similarity "
    "measure does not establish anatomical accuracy. These exploratory "
    "outputs are not used here as validated preprocessing products.",
    styles["BodyText"]
))

# --------------------------------------------------
# Next steps and reproducibility
# --------------------------------------------------

story.append(Paragraph("9. Next analysis stages", styles["Section"]))
next_steps = [
    "Select and document a defensible preprocessing strategy.",
    "Establish and validate brain extraction and spatial alignment.",
    "Estimate and inspect head motion and other relevant confounds.",
    "Apply documented preprocessing and confound handling.",
    "Extract regional time series using a prespecified atlas.",
    "Calculate static functional connectivity.",
    "Calculate carefully defined dynamic connectivity measures.",
    "Perform appropriate statistical analysis with confound and sensitivity checks.",
    "Evaluate evidence both consistent and inconsistent with PIF."
]
for item in next_steps:
    story.append(Paragraph("- " + item, styles["BodyText"]))
    story.append(Spacer(1, 3))

story.append(Paragraph("10. Reproducibility record", styles["Section"]))
story.append(Paragraph(
    f"Report generated: {datetime.now().isoformat(timespec='seconds')}",
    styles["SmallText"]
))
story.append(Paragraph(
    f"Python: {sys.version.split()[0]}; ReportLab: {reportlab.Version}.",
    styles["SmallText"]
))
story.append(Paragraph(
    "Primary input files: config/pif_month1_config.json; "
    "results/qc/pilot_intensity_summary.tsv; "
    "results/qc/pilot_intensity_timeseries.tsv; "
    "results/qc/pilot_intensity_missing.tsv; "
    "and the ten participant figures in figures/.",
    styles["SmallText"]
))
story.append(Spacer(1, 8))
story.append(Paragraph(
    "This report is generated from the current project files. "
    "Corrections to the configuration, QC outputs, or analysis "
    "methods should be followed by regeneration of the report.",
    styles["SmallText"]
))

doc.build(story, onFirstPage=footer, onLaterPages=footer)

print("PDF report created successfully.")
print("Output:", OUTPUT)
print("Size (bytes):", OUTPUT.stat().st_size)
print("Participants:", len(summary))
print("Figures included:", len(figure_paths))
