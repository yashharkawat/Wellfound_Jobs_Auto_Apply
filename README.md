# Wellfound Job Auto Applier

Automates parts of the job application flow on **Wellfound** (formerly AngelList Talent).

This project is intentionally **non-AI**: it uses your config answers and simple heuristics, and it supports a **dry-run** mode so you can validate login + selectors before sending applications.

## What it does

- Logs into Wellfound (auto with credentials, or manual login fallback)
- Searches jobs using your configured search terms
- Skips jobs based on configured blacklist words / companies
- Applies to jobs (Wellfound “Apply” popup) by:
  - optionally adding a note (cover-letter style) from your config
  - clicking “Send application”
- Writes application history to CSV (and failed attempts to a separate CSV)
- Includes a small Flask UI to view applied jobs history

## Setup

1. Create a Python venv and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Update config files in `config/`:

- `config/secrets.py` (email/password optional)
- `config/personals.py`
- `config/questions.py` (note template)
- `config/search.py`
- `config/settings.py`

## Run

Dry run (recommended first):

```bash
python run_bot.py --dry-run
```

Real apply:

```bash
python run_bot.py
```

## View history UI

```bash
python app.py
```

Then open `http://localhost:5000`.

## Disclaimer

Use at your own risk. Automating interactions may violate Wellfound’s Terms of Service and can lead to account restrictions. Prefer conservative settings (slow click gaps, manual review, dry-run first).

