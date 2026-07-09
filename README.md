# Bima Msaada

Bima Msaada is a Flask app and USSD callback that helps users understand insurance in plain language, compare cover sectors, estimate price ranges, read claim steps, and share community reviews.

## Features

- Web landing page with sector navigation
- USSD flow for learning, glossary lookup, cost estimates, claims help, and reviews
- Community review seed data with nicknames
- App-based review form
- SQLite-backed local storage

## Run locally

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:5001`.
