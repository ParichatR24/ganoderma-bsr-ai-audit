# AI Use & Verification Log

Transparent record of how AI tools assisted this project and how outputs were verified by the author.

| Date | Stage (Pre-event / In-event) | AI Tool Used | Purpose / What AI Assisted | Human Verification & Corrections |
| :--- | :--- | :--- | :--- | :--- |
| 2026-12-28 | Pre-event | Gemini | Researching hackathon rules, MY vs TH palm oil context, dataset options, and project planning | Cross-check dates, registration rules, and Eventbrite status with PIPress official page and `info@pipress.xyz`; verify paper claims against PDFs |
| TBD | Pre-event | Google Antigravity (VS Code) | Setting up starter scripts / checking `.gitignore` and repo structure | Review every diff manually before accepting; verify no raw data or secrets are staged |
| TBD | In-event (Day 1) | TBD | *[Fill in during Jan 23, 2027]* | *[Record checksum, split counts, and metric verification]* |
| TBD | In-event (Day 2) | TBD | *[Red-team prompting / failure review / slide polish]* | *[Manually inspect sample FN/FP images and confirm numbers against CSV logs]* |

## Rules Followed
- Raw dataset files (`data/raw/`) are not uploaded into chat prompts.
- All reported metrics must come from reproducible local/Colab runs saved in `results/`.
- All literature statistics must be verified against the original peer-reviewed paper or official agency report.