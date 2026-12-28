# Dataset Guide (Not Redistributed Here)

Raw imagery (~1.04 GB) is **excluded from Git** via `.gitignore` (`data/raw/`) to respect repository size limits and original hosting.

## Primary Dataset (Version 2 — Geographically Disjoint Split)
- **Title:** UAV RGB Image Dataset for Object Detection of Ganoderma-Affected Oil Palm Trees (v2)
- **DOI:** `10.17632/s23jvbpnr3.2`
- **Link:** https://data.mendeley.com/datasets/s23jvbpnr3
- **License:** CC BY 4.0 (Bina Nusantara University — Mimboro & Soeparno)
- **Overview:** 1,352 UAV RGB tiles (640×640 px, ~0.0408 m/px, captured Aug 2023); 9,400 COCO-formatted canopies (`722` Ganoderma-affected, `8,678` `survey-negative-normal`).
- **Standard Splits:** Train `1,128` / Val `106` / Test `118` tiles (geographically disjoint blocks; no pre-applied augmentation).

## Comparison Baseline (Version 1)
- **Compare v1 vs v2:** https://data.mendeley.com/datasets/compare/s23jvbpnr3
- **Note:** v1 (`1,133` images) uses earlier split/augmentation setup — useful only for illustrating spatial/augmentation leakage against v2.

## Local Setup & Integrity Check
1. Download the dataset archives manually into `data/raw/` (keep untouched as raw copies).
2. Read the accompanying `DATASET_CARD.md` and `SHA256SUMS.csv`.
3. Run checksum verification locally before starting experiments (see `src/verify_dataset.py` once added).

## Known Limitations (Disclose in Experiments & Pitch)
- Single plantation in Indonesia, captured in a single month (August 2023).
- `survey-negative-normal` labels are **not** molecularly confirmed (qPCR/LAMP/CRISPR). Latent infections may exist in the negative class.
- No separate labels for other foliar stresses (e.g., drought, nutrient deficiency).
- Results cannot be assumed to generalize directly to Malaysian peat or mineral soils without local lab-verified validation.