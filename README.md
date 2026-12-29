# Auditing AI for Early *Ganoderma* BSR Detection in Oil Palm

Solo submission for **Global Innovation Hackathon · Malaysia 2027** (Domain 01: *AI for Malaysia: Industry & Society — Agriculture & Food*).

## 1. Research Question & Approach
Basal Stem Rot (*Ganoderma* spp.) spreads underground before visible canopy symptoms appear, causing heavy yield losses across Southeast Asia. Published UAV-based AI detectors frequently report high accuracy under conditions that may not hold in real plantations—especially due to **spatial data leakage**, **class imbalance**, and **unverified negative labels**.

Following the `Research → Build → Break → Prove` workflow, this project audits how detection reliability behaves when those assumptions are stress-tested, and translates the findings into a **human-in-the-loop screening threshold** rather than claiming deployment readiness.

## 2. Transparency: Pre-Event vs. In-Event Work
- **Pre-event Setup (before Jan 23, 2027):** Repository structure, `.gitignore`, dataset integrity guide (`data/README.md`), dataset verification script (`src/verify_dataset.py`), literature audit notes (`docs/literature_audit.md`), and initial `AI_USE_LOG.md`. Baseline setup snapshot tagged at `pre-event-setup`.
- **In-event Work (Jan 23–24, 2027):** Split-strategy benchmark (naive random split vs. geographically disjoint split), simulated asymptomatic label-noise stress tests (5–20%), manual failure-case inspection, triage cost-sensitivity analysis, and final pitch deck (`v1.0-hackathon-final`).

## 3. Repository Structure
```text
ganoderma-bsr-ai-audit/
├── README.md                  # Project overview, reproducibility & results summary
├── AI_USE_LOG.md              # Explicit log of AI assistance & human verification
├── .gitignore                 # Excludes raw imagery (~1.04 GB), weights, and secrets
├── data/
│   ├── README.md              # Dataset citation, DOI, download & limitations guide
│   └── raw/                   # Local only (ignored by Git)
├── docs/
│   └── literature_audit.md    # Systematic comparison of BSR detection studies
├── notebooks/                 # Experiment notebooks (added during event)
├── src/
│   └── verify_dataset.py      # SHA-256 checksum & COCO split/class audit script
├── results/                   # Small CSV summaries and figures only
└── slides/                    # Final presentation deck (added at submission)