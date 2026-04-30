# Final Submission Checklist

## Required Assignment Components

- Jupyter notebooks are present.
- HTML report is present at `docs/index.html`.
- Note on AI use is present.
- README is present.
- ACLED is the primary dataset.
- Python is the primary programming language.

## Files to Review Before Submission

- `README.md`
- `note_on_ai_use.md`
- `requirements.txt`
- `data/raw/acled_sudan_2022_2025.csv`
- `data/processed/acled_sudan_clean.csv`
- `code/01_data_cleaning.ipynb`
- `code/02_exploratory_analysis.ipynb`
- `code/03_main_analysis.ipynb`
- `code/Z_generate_report.py`
- `docs/index.html`
- `outputs/tables/main_findings_for_report.csv`
- `outputs/tables/final_submission_audit.txt`

## Reproducibility Check

Run from the project root:

```bash
python code/00_raw_data_audit.py
python code/Z_generate_report.py
python code/Z_final_submission_audit.py
```

Review notebooks in order:

- `code/01_data_cleaning.ipynb`
- `code/02_exploratory_analysis.ipynb`
- `code/03_main_analysis.ipynb`

## Academic Integrity Check

- No fabricated data.
- No fabricated citations.
- Claims traceable to computed tables.
- AI-use note still needs final student review.

## Final Manual Checks

- Open `docs/index.html` locally.
- Confirm figures load.
- Confirm README key findings match report.
- Confirm `note_on_ai_use.md` is completed separately.
- Confirm no unwanted `.tmp` files are submitted.
