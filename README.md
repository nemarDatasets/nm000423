[![DOI](https://img.shields.io/badge/DOI-10.82901%2Fnemar.nm000423-blue)](https://doi.org/10.82901/nemar.nm000423)

# Oscillatory vs. non-oscillatory subthalamic beta activity in Parkinson's disease [Dataset]

Subthalamic nucleus (STN) local field potentials recorded at rest from 21 patients with Parkinson's disease. The
signals are the float32 values from Zenodo record 10078352, converted to BrainVision without changing the values.
The dataset is licensed CC-BY-4.0.

## Source

- Dataset record: https://zenodo.org/records/10078352 (DOI 10.5281/zenodo.10078352), version 1.0.0, published
  2023-11-07, CC-BY-4.0.
- Article: Jesús Pardo-Valencia, Carla Fernández-García, Fernando Alonso-Frech, Guglielmo Foffani. “Oscillatory vs.
  non-oscillatory subthalamic beta activity in Parkinson's disease.” J Physiol (2024), doi:10.1113/JP284768.

The Zenodo record holds `dataset_1.zip` (33 OFF `.mat` files), `dataset_2.zip` (42 `.mat` files, 21 OFF and 21 ON)
and `README.txt`. Those original files are not part of this NEMAR copy: `sourcedata/` was removed on 2026-12-25.
Download them from the Zenodo record if you need them.

## Ethics

All patients gave written informed consent. All procedures were conducted in accordance with the Declaration of
Helsinki and approved by the Ethics Committee at Hospital Clínico San Carlos (internal code 13/316).

## Recording and medication details

- `ses-dataset1` contains the release dataset 1: all patients recorded OFF medication.
- `ses-dataset2` contains the release dataset 2: the OFF-ON medication protocol. `acq-medoff` and `acq-medon`
  identify the medication state, and all recordings use `task-rest`.
- `MASTN` and `LASTN` denote the more- and less-affected subthalamic nuclei, respectively. When both STN vectors
  have equal length, they are stored as one two-channel recording; otherwise they remain separate runs.
- Dataset-2 OFF recordings are omitted from BIDS `ses-dataset2` when all dataset-2 OFF `.mat` vectors for that
  patient are bit-identical to dataset-1 OFF: those **7** skipped groups are `P1`, `P2`, `P4`, `P13`, `P15`, `P20`,
  and `P21` (`skipped_duplicate_ds2_off` in `code/conversion_report.json`). For patients where only one STN matched dataset-1 OFF (`P9` `LASTN`, `P11`
  `MASTN`, `P12` `LASTN`, `P17` `MASTN`, listed in `identical_ds1_ds2_off`), `ses-dataset2` retains the dataset-2 OFF
  recordings; consequently, `47` of the `49` BrainVision `.eeg` files have distinct SHA-256 checksums, while
  `sub-09_ses-dataset2_task-rest_acq-medoff_run-1_ieeg.eeg` (`P9_2_OFF_LASTN.mat`) and
  `sub-17_ses-dataset2_task-rest_acq-medoff_run-2_ieeg.eeg` (`P17_2_OFF_MASTN.mat`) remain bit-identical to their
  `ses-dataset1` counterparts.

## Verified inventory and measurements

There are exactly 21 participants (`sub-01` through `sub-21`), 34 subject-sessions, and 49 BrainVision iEEG
recordings totaling 1.9605139 hours (1.96 h). Every recording has DBS channels: 32 recordings have 1 channel and
17 recordings have 2 channels.

The sampling-rate mapping is complete across all 21 participants and 49 recordings:

| Sampling rate | Participants | Recordings |
|---|---|---:|
| 5000.0 Hz | sub-01, sub-02, sub-03, sub-04, sub-20 | 9 |
| 8333.0 Hz | sub-18 | 1 |
| 10204.0 Hz | sub-07 | 2 |
| 10417.0 Hz | sub-05, sub-06, sub-08, sub-09, sub-10, sub-11, sub-12, sub-13, sub-14, sub-15, sub-16, sub-17, sub-19, sub-21 | 37 |

The release does not state physical units, reference montage, or hardware filters; the BIDS channel units and
reference are therefore `n/a`. The BrainVision values are preserved source values, not an inferred electrode-unit
conversion.

## Directory layout

```text
.bidsignore
.gitattributes
LICENSE
dataset_description.json
participants.tsv
participants.json
space-Other_electrodes.json
CHANGES
README
derivatives/
  neuralreport/
    README.md
    dataset_description.json
    report.html
    summary.json
code/
  bids_common.py
  bv_common.py
  convert_stnbeta.py
  conversion_report.json
sub-01/ ... sub-21/
  ses-dataset1/ and, where present, ses-dataset2/
    ieeg/                      *_ieeg.{vhdr,eeg,vmrk,json}, *_channels.tsv,
                               *_space-Other_electrodes.tsv, *_space-Other_coordsystem.json
    *_scans.tsv
```

The `ses-dataset2` directory is present only for subjects with BIDS recordings in that session.

## Units and scaling

Stored iEEG values represent volts at the A/D input after amplifier gain, with the known grid/clipping range preserved and unknown per-patient amplifier gain.
