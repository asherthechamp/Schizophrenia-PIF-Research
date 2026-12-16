# PIF Month 1 — Analysis Log

Chronological record of research procedures and decisions.

## Master configuration established

- **Date (UTC):** 2026-12-16T11:39:08+00:00
- **Status:** completed
- **Details:** Validated study configuration for ds000030, primary cohort of 172 participants, and exploratory pilot of 10 participants.
- **Python:** 3.13.13

## Pilot whole-image intensity QC

- **Date (UTC):** 2026-12-16T11:58:37+00:00
- **Status:** completed
- **Details:** Analyzed all 10 pilot participants and 152 volumes each. Generated participant-level summary, 1520 volume-level observations, an empty missing-data table, and 10 participant figures. Exploratory whole-image intensity QC only; no motion or artifact exclusion conclusions.
- **Python:** 3.13.13

## Interim exploratory PDF report generated

- **Date (UTC):** 2026-12-16T12:43:42+00:00
- **Status:** completed
- **Details:** Generated reports/interim/PIF_Month1_Interim_Exploratory_Report.pdf using ReportLab 5.1.3. The report includes dataset and cohort context, pilot intensity QC summary, ten participant figures, methods, limitations, and next steps. Exploratory only; preprocessing, connectivity, and statistical analyses remain not started.
- **Python:** 3.13.13

## Pilot fMRIPrep motion QC

- **Date (UTC):** 2026-12-16T13:26:08+00:00
- **Status:** completed
- **Details:** Retrieved fMRIPrep resting-state confounds for all 10 pilot participants from ds000030_R1.0.5. Validated 152 rows per participant, six finite motion parameters, and 151 valid FD values per participant. Generated participant-level motion summaries, 1520 volume-level records, and a ten-panel FD time-series figure. Group differences are descriptive only; no participants or volumes were excluded. Derivative provenance and motion-related confounding must be addressed before connectivity analysis.
- **Python:** 3.13.13

## Visual inspection of pilot FD time series

- **Date (UTC):** 2026-12-16T13:59:53+00:00
- **Status:** completed
- **Details:** Visually inspected the ten-participant FD time-series plot. sub-50004 showed clusters of consecutive elevated FD values; sub-50006 showed a mixture of isolated spikes and clusters; sub-10171 showed sustained elevated FD across much of the scan. The other seven participants showed different patterns, not yet formally classified. These are qualitative observations only; no exclusions or censoring decisions were made.
- **Python:** 3.13.13

