<<<<<<< HEAD
# SpendWell

An AI-powered personal finance tracker. Python + Streamlit + Pandas + Plotly + SQLite, with an optional LLM assistant.
Palette: Wine `#4A1220`, Rose gold `#E3A68F`, Blush `#F6DCD3`. Fonts: Cormorant Garamond + Jost.

**Full guide (run, deploy, how to change things): see `GUIDE.md`.**

## Features
- **Navigation**: a light rounded top bar with the main pages, a **More** dropdown for the rest (one **Menu** dropdown on phones), a month picker and a **Log out** button in the corner
- **Insights** page: health score breakdown, month-end forecast chart, safe-to-spend per day, unusual spends, recurring bills with due dates, and suggestions
- **Home**: income, spend, balance, savings rate, month-end forecast, financial health score (0-100), safe-to-spend per day, budget alerts, unusual-spend alerts, upcoming bills, suggestions
- **Add & Import**: manual entry with auto-categories, bank CSV import with duplicate protection, sample data
- **Budgets** with progress bars and overspend alerts, **Goals** with monthly saving targets
- **Pay**: builds a UPI link and QR that opens your own UPI app (SpendWell never holds money or sees your UPI PIN)
- **Bank Accounts**: consent flow (request, approve, sync, revoke, delete data) on a fictional sandbox bank, with a slot for a licensed Account Aggregator partner
- **Assistant**: LLM answers from summarised numbers; works offline with rule-based tips if no API key
- **Security**: PIN lock (scrypt-hashed), encrypted consent tokens (Fernet), no bank passwords, CSRF protection on

## Open the website locally
```bash
cd spendwell
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
Your browser opens at **http://localhost:8501**. Create a PIN, then go to **Add & Import → Sample data → Load sample data**.
On the same Wi-Fi, open the "Network URL" Streamlit prints on your phone to test mobile.

Optional AI key: `export ANTHROPIC_API_KEY=...` (Windows: `setx ANTHROPIC_API_KEY ...`), or put it in `.streamlit/secrets.toml`:
`ANTHROPIC_API_KEY = "..."`. Run tests with `pytest`.

## Deploy (free): Streamlit Community Cloud
1. Push this folder to a GitHub repo (`.gitignore` already excludes the database, key and secrets).
2. Go to https://share.streamlit.io → New app → choose the repo, branch `main`, main file `app.py`.
3. Advanced settings → Secrets, paste:
   ```toml
   ANTHROPIC_API_KEY = "your-key"
   SPENDWELL_SECRET = "any-long-random-string"
   ```
4. Deploy. You get a public `https://<name>.streamlit.app` link.
Note: free hosting has an ephemeral disk, so SQLite data resets when the app restarts. Fine for demos; use Supabase for real use.

## Deploy with Docker (Render / Railway / any VPS)
```bash
docker build -t spendwell .
docker run -p 8501:8501 -e ANTHROPIC_API_KEY=... -e SPENDWELL_SECRET=... -v spendwell-data:/app/data spendwell
```
On Render/Railway: create a Web Service from the repo, use the Dockerfile, set the same env vars and attach a persistent disk at `/app/data`.

## Real banks: what is possible
In India, live bank data flows through the RBI Account Aggregator framework, and only regulated entities (FIUs) can request it, always with the customer's revocable consent. A student project cannot register directly, so SpendWell ships with a sandbox provider and `AAProvider` in `core/banks.py` as the integration point for a licensed partner. For real data today, import bank statement CSVs.

## Next: Supabase (login + persistent database)
Create `transactions`, `budgets`, `goals`, `bank_links` tables mirroring `core/db.py`, with a `user_id uuid` column and row-level security `user_id = auth.uid()`. Add Supabase email login, set `USER` in `app.py` to the user id, and re-implement the functions in `core/db.py`.

## Layout
`app.py` UI · `core/db.py` storage · `core/analytics.py` finance maths · `core/importer.py` CSV parser · `core/categorize.py` rules · `core/ai.py` assistant · `core/banks.py` bank consent layer · `core/payments.py` UPI links · `core/security.py` PIN + encryption · `core/theme.py` palette/CSS · `tests/`
=======
# Spendwell
A personal Finance Tracking Platform
>>>>>>> 04488c6bfac190d1fbf81b24794f117f2cb77875
