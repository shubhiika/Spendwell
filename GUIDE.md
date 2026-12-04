# SpendWell: Complete Guide

## 1. What you have
SpendWell is a personal finance web app written in Python.
- **Front end**: Streamlit, styled by `core/theme.py` (wine / rose-gold / blush palette, Cormorant Garamond + Jost fonts)
- **Back end**: plain Python modules in `core/` and a SQLite database file (`data/spendwell.db`)
- **AI**: optional Anthropic API key. Without it the assistant gives rule-based tips.

| File | What it controls |
|---|---|
| `app.py` | Every screen: top bar, Home, Add & Import, Transactions, Budgets, Insights, Goals, Pay, Bank Accounts, Assistant |
| `core/theme.py` | Colours, fonts, all CSS, chart styling |
| `core/categorize.py` | Keywords that decide categories (Swiggy → Food & Dining) |
| `core/analytics.py` | All maths: totals, forecast, health score, anomalies, recurring bills |
| `core/importer.py` | Reads bank CSV statements |
| `core/db.py` | Database tables and queries |
| `core/ai.py` | The assistant (model name, instructions, what data it sees) |
| `core/banks.py` | Bank consent layer (sandbox now, licensed partner later) |
| `core/payments.py` | UPI payment links and QR |
| `core/security.py` | PIN hashing and encryption |
| `.streamlit/config.toml` | Base Streamlit theme |
| `tests/` | Automated checks. Run with `pytest` |

## 2. Run it on your computer
```bash
cd spendwell
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
Open **http://localhost:8501**. First visit: create a PIN, then *Add & Import → Sample data → Load sample data*.
To see it on your phone (same Wi-Fi), open the "Network URL" shown in the terminal.

Optional AI key (Mac/Linux): `export ANTHROPIC_API_KEY="your-key"` before `streamlit run app.py`.
Windows PowerShell: `$env:ANTHROPIC_API_KEY="your-key"`. Or create `.streamlit/secrets.toml` containing `ANTHROPIC_API_KEY = "your-key"` (never commit this file).

## 3. Deploy (get a public link)

### Option A: Streamlit Community Cloud (free, easiest)
1. Create a GitHub account and a new **private or public** repository.
2. Upload the project (see section 4 for the commands). `.gitignore` already keeps your database, key and secrets out.
3. Go to **share.streamlit.io**, sign in with GitHub, click **Create app**, pick your repo, branch `main`, main file `app.py`.
4. Open **Advanced settings → Secrets** and paste:
   ```toml
   ANTHROPIC_API_KEY = "your-key"
   SPENDWELL_SECRET = "a-long-random-string-you-invent"
   ```
5. Click **Deploy**. In a couple of minutes you get `https://your-name.streamlit.app`.

Limit: the free disk is temporary, so the SQLite data resets whenever the app restarts or redeploys. This is fine for a demo or viva. Reload sample data each time. For lasting data use option B or Supabase (section 7).

### Option B: Docker on Render / Railway (keeps data)
1. Push the project to GitHub.
2. On Render: **New → Web Service →** your repo → Environment **Docker**.
3. Add environment variables `ANTHROPIC_API_KEY` and `SPENDWELL_SECRET`.
4. Add a **persistent disk** mounted at `/app/data` (paid on most hosts).
5. Deploy. Railway works the same way with a volume at `/app/data`.

Test the image locally first: `docker build -t spendwell . && docker run -p 8501:8501 -v spendwell-data:/app/data spendwell`

### After deploying
- Open the link on your phone and on a laptop and click through every page.
- Anyone with the link can reach the login screen. The PIN protects the data, but this is a single-user design. For several users, add real accounts (section 7).

## 4. How to make a change and publish it
Always use this loop:
1. **Edit** the file on your computer (VS Code).
2. **Run locally**: `streamlit run app.py`. Streamlit shows "Source file changed. Rerun" at the top right. Click *Always rerun*.
3. **Test**: `pytest`.
4. **Publish**:
   ```bash
   git add .
   git commit -m "Describe your change"
   git push
   ```
   Streamlit Cloud, Render and Railway redeploy automatically within a minute or two.

First-time Git setup, from inside the project folder:
```bash
git init && git add . && git commit -m "SpendWell"
git branch -M main
git remote add origin https://github.com/<you>/spendwell.git
git push -u origin main
```
If a change breaks things: `git log --oneline`, then `git revert <commit-id>` and push.

## 5. Common changes (recipes)

**Change colours**: `core/theme.py`, top of file. Edit `WINE_DEEP`, `WINE`, `WINE_SOFT`, `ROSE`, `BLUSH`. Everything (CSS, charts, ring, badge) follows. Also update the same five hex values in `.streamlit/config.toml`. The round badge and ring in `app.py` contain `#E3A68F` and `#2A0A12`; search and replace those two as well.

**Change fonts**: `core/theme.py`: set `DISPLAY_FONT` and `TEXT_FONT` to any family on fonts.google.com (exact name). Good display alternatives: "Playfair Display", "Bodoni Moda", "Fraunces". Good text fonts: "DM Sans", "Inter", "Manrope".

**Change currency**: `app.py`: `CUR = "₹"`. Also change `₹` in the assistant placeholder text.

**Change wording or headings**: search for the text in `app.py`. Words inside `<em>…</em>` appear in italic rose gold.

**Add or edit categories / keywords**: `core/categorize.py`. Add a word to a list (e.g. add "dunzo" under Groceries) or add a whole category to `EXPENSE_RULES`. New categories automatically appear in forms and budgets.

**Change the budget warning level**: `core/analytics.py` → `budget_status`: the `>= 80` line.

**Change the health score weights**: `core/analytics.py` → `health_score` (40/30/15/15 points).

**Change the AI model or its personality**: `core/ai.py`. Set the `SPENDWELL_MODEL` environment variable, or edit `SYSTEM` to change tone and rules. Only summaries are sent; edit `build_context` to change what the model sees.

**Add a new page** (e.g. "Reports"):
1. In `app.py` add `"Reports"` to the `MORE` list (or `PRIMARY` to show it in the bar).
2. Write `def page_reports(): heading("Review", "Your <em>reports</em>", "…")` plus your content.
3. Add `"Reports": page_reports` to the dictionary at the very bottom.

**Add a new column to transactions** (e.g. "notes"): add it in `core/db.py` (`CREATE TABLE` and the INSERT/SELECT), in `add_transactions`, then in the form in `page_add`. Delete `data/spendwell.db` when developing so the table is recreated (this erases local data).

**Support another bank's CSV**: `core/importer.py`. Add the bank's column names to `DATE_COLS`, `DESC_COLS`, `AMOUNT_COLS`, `DEBIT_COLS`, `CREDIT_COLS`.

**Reset everything locally**: stop the app, delete `data/spendwell.db`, restart (you will create a new PIN).

**Forgot the PIN (local)**: delete `data/spendwell.db` (this removes your data), or in Python run `db.set_setting("pin_hash", "", "local")`.

## 6. Bank connection: the honest picture
In India, live bank data comes through the RBI **Account Aggregator** framework. Only regulated entities (FIUs) can request it, always with the customer's revocable consent, so a student project cannot register directly.
- Today: bank statement CSV import (real data) and the sandbox bank (fictional data, full consent flow).
- Later: partner with a licensed FIU / AA gateway provider and implement `AAProvider` in `core/banks.py` (create consent, handle the signed callback, fetch encrypted data, map to transactions). Keep consent revocable and never store bank passwords.
- **Payments** use UPI deep links: SpendWell opens the user's UPI app and never holds money. It cannot confirm a payment, so the user taps "I have paid" to record it.
Describe it this way in your report; do not claim live bank integration.

## 7. Next upgrades
1. **Supabase** (login + permanent cloud database): create tables mirroring `core/db.py` with a `user_id uuid` column and row-level security `user_id = auth.uid()`; add email login; set `USER` in `app.py` to the signed-in user's id; re-implement the functions in `core/db.py` using the `supabase` package. Nothing else changes.
2. **Reports**: monthly PDF/Excel export.
3. **Smarter categories**: train a simple classifier on the user's corrected categories.
4. **Notifications**: email or WhatsApp reminders for bills and budget alerts.

## 8. Troubleshooting
| Problem | Fix |
|---|---|
| `streamlit: command not found` | Activate the virtual environment, then `pip install -r requirements.txt` |
| Fonts look plain | Fonts load from Google Fonts, so you need internet. Otherwise a serif fallback is used. |
| Navigation buttons look plain or the bar is not rounded | Your Streamlit is older than 1.50. Run `pip install -U streamlit`. |
| `width="stretch"` error | Same: upgrade Streamlit. |
| Data disappeared after deploy | Free hosting disk is temporary. Use a persistent disk or Supabase. |
| AI says "not configured" | `ANTHROPIC_API_KEY` is missing. Set it and restart. |
| CSV import says columns missing | The bank uses different headings. Add them in `core/importer.py`. |
| Blank page after a code edit | Read the red error in the terminal, fix, save, rerun. |

## 9. Before you demo
- Load sample data, set a Rent budget below the sample spend to trigger the alert, add a goal.
- Walk through: Home → Add & Import → Budgets → Goals → Pay (create a link) → Bank Accounts (request, approve, sync, revoke) → Assistant.
- Keep an API key ready, or say clearly that the assistant is in offline mode.

## 10. Top navigation bar and changing the UI (quick reference)
The top bar is a light pill-shaped bar that floats above the page, with a dark month pill and a dark Log out pill. It is built in `app.py` inside `with st.container(key="topbar"):` (logo | page links and a More dropdown | month picker | Log out). On screens narrower than 1060 px the links collapse into one Menu dropdown. Its look is the `.st-key-topbar`, `.st-key-more_wrap`, `.st-key-menu_wrap` and `.st-key-logout` rules in `core/theme.py`.

| Want to | Where | Do |
|---|---|---|
| Add / rename / reorder pages | `app.py` → `PRIMARY` (shown in the bar) and `MORE` (in the dropdown), and the dictionary on the last lines | Keep names identical everywhere. Move a name from `PRIMARY` to `MORE` when the bar gets crowded |
| Change logo text | `app.py` → `LOGO` | Edit the string |
| Resize logo / links / menu / month / Log out | `st.columns([2.2, 7.0, 1.0, 1.5, 1.5]` | Change the relative widths |
| Stop bar sticking | `theme.py` → `.st-key-topbar` | Remove `position: sticky; top: .5rem; z-index: 999;` |
| Bar colour, link size, active underline | `theme.py` → `.st-key-topbar` and `.st-key-topbar .stButton > button` | Edit `background`, `font-size`, and the `box-shadow: inset 0 -2px 0` line on the primary (active) button |
| Change when links fold into the Menu | `theme.py` → `@media (max-width: 1060px)` | Change the 1060 |
| Link widths (stop text wrapping) | `app.py` → `st.columns([0.8, 1.45, 1.3, 1.0, 1.0, 0.9]` | One number per link, last one is More |
| Log out button look | `theme.py` → `.st-key-logout` | Edit `background` and `border-radius` |
| Reorder Home sections | `page_home()` | Move whole `section(...)` blocks and renumber |
| Side-by-side layout | `a, b = st.columns([2, 1])` | Numbers are width ratios |
| Number of suggestion tiles / alerts | `tips[1:5]` / `.head(3)` | Change the numbers |
| Grids (cards, steps, tiles, hero) | `theme.py` → `.sw-cards`, `.sw-steps`, `.sw-tiles`, `.sw-hero` | Edit `grid-template-columns` |
| Page width | `theme.py` → `.block-container` | `max-width` |
| Mobile layout | `theme.py` → `@media (max-width: 860px)` | Edit what stacks |
| Fonts | `theme.py` → `DISPLAY_FONT`, `TEXT_FONT` | Any Google Fonts family name |
| Colours | `theme.py` (5 constants) + `.streamlit/config.toml`; search `#E3A68F` and `#2A0A12` in `app.py` | Replace values |

Experiment safely: change one thing, save, look, and use `git checkout app.py` to undo.
A longer written report with a feature guide, architecture picture and viva Q&A is provided as a separate document.
