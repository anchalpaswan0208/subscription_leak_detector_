# Subscription Leak Detector

An AI/ML-powered web application that reads a user's bank statement and automatically detects recurring subscriptions — even when merchant names are messy or inconsistent — flags which ones are likely being wasted, and tracks silent price increases over time.

## The Problem

Bank statements list the same subscription under different, inconsistent names (e.g. `NETFLIX.COM 8829 CA` vs `NETFLIX*STREAM`), making manual tracking unreliable. Existing budgeting apps show total spending but never identify which charges are recurring, which have quietly increased in price, or which are safe to cancel.

## What This Project Does

1. **Upload** a bank statement (CSV)
2. **Clean & resolve merchant names** — NLP text cleaning + fuzzy matching groups messy variants of the same merchant into one canonical entity
3. **Detect recurring charges** — statistical analysis of transaction gaps and amount stability identifies genuine subscriptions
4. **Score risk** — an explainable, confidence-scored "cancel candidate" flag with a human-readable reason (e.g. *"price increased 27% over time; confirmed recurring pattern"*)
5. **Track price history** — a price-creep chart shows silent price increases per subscription
6. **Simulate savings** — an interactive calculator shows projected annual savings from hypothetically cancelling subscriptions
7. **Learn from feedback** — users confirm or reject flagged subscriptions, and this feedback adjusts future risk scoring (active learning loop)

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript, Chart.js |
| Backend | Python, Django, Django REST Framework |
| Database | MySQL |
| ML / NLP Pipeline | Pandas, RapidFuzz, Scikit-learn, NumPy |
| Data Prototyping | Jupyter Notebook |
| Synthetic Data | Faker |
| Dev Environment | VS Code, Git & GitHub |

## Project Structure

```
ghost-subscription-tracker/
├── config/              # Django project settings, URLs
├── transactions/        # Transaction model, CSV upload API
├── merchants/            # Merchant model (canonical entities)
├── subscriptions/          # Subscription model, price history, feedback API
├── insights/                # Dashboard views, authentication
├── ml_pipeline/               # Standalone ML/NLP logic (clean, cluster, recurrence, risk_score)
├── templates/                  # HTML pages (dashboard, login, signup)
├── static/                      # CSS and JavaScript
├── notebooks/                    # Jupyter prototyping notebooks
├── requirements.txt
└── manage.py
```

## How It Works (Architecture)

```
User uploads CSV
      ↓
Django REST API (transactions/views.py)
      ↓
ML Pipeline (ml_pipeline/)
  1. clean.py       → normalize merchant text
  2. cluster.py      → fuzzy-match similar merchants into groups
  3. recurrence.py    → detect recurring payment patterns
  4. risk_score.py     → generate explainable risk scores
      ↓
Saved to MySQL (Merchant, Transaction, Subscription, PriceHistory)
      ↓
Dashboard (templates/dashboard.html + static/js/app.js)
  - Subscription cards with risk badges
  - Price-history chart (Chart.js)
  - Savings simulator
  - Feedback buttons → feed back into future risk scoring
```

## Setup & Installation (Windows)

Python 3.12 is recommended (the project uses Django 5.1). SQLite is the default
for local development, so no database server or credentials are required.

From the repository folder, run:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000/`, sign up, then log in and upload a CSV with
`date`, `raw_merchant_text`, and `amount` columns. To use the Django admin,
create an admin user in another terminal with
`.\.venv\Scripts\python.exe manage.py createsuperuser`.

An example synthetic statement is available at
[`samples/sample_bank_statement.csv`](./samples/sample_bank_statement.csv).
It contains recurring subscriptions, recurring household bills, and one-off
purchases for trying the upload and detection flow. The data is fictional.

### Optional MySQL configuration

The project can use MySQL by setting environment variables before running
Django. Create the database first, then in PowerShell set:

```powershell
$env:DB_ENGINE = "mysql"
$env:DB_NAME = "ghost_subscription_tracker"
$env:DB_USER = "root"
$env:DB_PASSWORD = "your-local-password"
$env:DB_HOST = "localhost"
$env:DB_PORT = "3306"
```

`DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, and comma-separated `DJANGO_ALLOWED_HOSTS`
can also be set through the environment. The built-in secret key and debug
defaults are for local development only; set a private key and disable debug
before any non-local deployment. Do not commit credentials.

## Generating Test Data

Since real bank statements aren't available for testing, a synthetic data generator (built with Faker, prototyped in `notebooks/`) creates realistic bank statement CSVs with known recurring merchants baked in — used to validate the ML pipeline's precision and recall against a verifiable ground truth.

## Evaluation Results

Tested against a synthetic dataset with 6 known recurring merchants:
- **Precision:** 100% (no false positives among 71 total clusters)
- **Recall:** ~83% (5 of 6 known subscriptions correctly detected; the one miss was an annual subscription with only 2 data points — a known limitation of gap-based detection for low-frequency merchants)

## Known Limitations

- Relies on a manually uploaded CSV — no live bank API integration yet
- Cannot verify actual usage of a subscription, only infers likelihood from payment patterns
- Annual/low-frequency subscriptions are harder to confidently detect with limited transaction history
- Merchant abbreviation handling (e.g. "AMZN" → "Amazon") currently relies on a small manually curated dictionary rather than a learned model

## Future Scope

- Direct bank API integration for automatic, real-time tracking
- Deep learning–based merchant name embeddings for smarter matching
- Mobile app with push notifications for price increases
- Multi-user/family account duplicate-subscription detection
- Crowdsourced, anonymized price benchmarking across users

## Team

- Shubh Shekhar Jha
- Anchal Paswan
- Karma

**Department of Information Technology**
Maharaja Surajmal Institute of Technology, Janakpuri, New Delhi
