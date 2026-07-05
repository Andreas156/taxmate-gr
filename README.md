# TaxMate GR

A Streamlit app for estimating Greek personal salary/pension tax, payroll (μικτά ↔ καθαρά), gifts/leave bonuses, and building a simple tax-filing report — with a guided questionnaire, a document Vault (lightweight OCR/text extraction), and an advisor that flags likely inconsistencies. It produces an estimate, not an official AADE clearance.

Tax/payroll rules live in `config/tax_rules_2025.json` and are meant to be reviewed/edited each year.

## Run locally

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The app creates `data/`, `evidence/`, and `exports/` on first run (case saves and uploaded documents). These are git-ignored — they're per-user runtime data, not part of the app.

Optional: OCR on uploaded images/scanned PDFs requires the `tesseract-ocr` binary on the host (with Greek language data, `tesseract-ocr-ell`) — text-based PDFs and `.txt/.csv/.html` uploads work without it.

## Deploy to Streamlit Community Cloud

1. Push this folder to a GitHub repo (or a subfolder of one, as here).
2. On [share.streamlit.io](https://share.streamlit.io), create a new app pointing at this repo, branch, and `taxmate-gr/app.py` as the main file path.
3. `.streamlit/config.toml` in this folder already sets the dark theme; no extra secrets are required.
4. Community Cloud's filesystem is ephemeral between deploys/restarts — treat `data/`/`evidence/`/`exports/` as scratch space, not durable storage. Use the in-app "Κατέβασμα JSON report" / rules download buttons to keep a copy of anything important.

## Notes

- All estimates are indicative. The app explicitly is not a substitute for the official AADE tax clearance (εκκαθαριστικό) — see the in-app disclaimers on the Report and Advisor pages.
- Single-user, local-data model: there is no authentication or multi-tenant isolation. Don't deploy a public instance with real personal data unless you control access to it.
