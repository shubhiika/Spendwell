# SpendWell: Overall Project Report

Version 2 · December 4, 2026 · @Shubhika

This report covers the whole project and what changed in this version: the new top bar, the Log out button, the Insights page, and the smart features. Sections 1 to 3 describe the project, sections 4 to 6 describe this update, and sections 7 to 10 cover testing, limits, running the app and viva answers.

---

## 1. Overview

SpendWell is a web app that records your income and spending, checks it against budgets, and explains your month in plain language. It runs in any browser, on a laptop or a phone.

**The problem.** Money information is spread across bank apps, cash spends, spreadsheets and memory. Most trackers list transactions but do not say what they mean.

**Who it is for.** Students and young adults who want a clear monthly picture, and anyone learning how data analysis and AI fit into a real product.

**What it does**

- Records transactions by hand, from a bank statement CSV, or from sample data
- Puts each transaction into a category automatically
- Shows income, spending, balance, savings rate and a month-end forecast
- Tracks monthly budgets and warns you before and after you overspend
- Tracks savings goals and shows the monthly amount needed
- Scores your financial health from 0 to 100 and gives suggestions
- Creates UPI payment links and QR codes
- Answers questions in a chat assistant that only reads summary numbers

**What it does not do.** It does not connect live to real bank accounts. Real bank data comes in through CSV import. A fictional sandbox bank shows how the consent flow would work (see section 8).

## 2. Tech stack

The whole app is Python, so one language covers the screens, the maths and the database.

| Layer | Tool | Why |
|---|---|---|
| Language | Python 3.12+ | Strong data libraries |
| Web framework | Streamlit 1.50+ | Builds the web pages from Python only |
| Data maths | Pandas | Grouping, filtering and monthly totals in a few lines |
| Charts | Plotly | Hover charts, coloured to match the theme |
| Database | SQLite | One file, no server, easy to back up |
| AI assistant | Anthropic API (optional) | Natural answers; rule-based tips if there is no key |
| Security | scrypt (PIN), Fernet (encryption) | Standard, well-tested methods |
| QR codes | segno | Pure Python |
| Styling | Custom CSS and Google Fonts | Wine and rose-gold look |
| Testing | pytest | Checks the finance maths and security code |
| Hosting | Streamlit Community Cloud, or Docker on Render / Railway | Free demo link, or a version that keeps data |

**Trade-off.** Streamlit is quick to build with but gives less control over layout than React. The CSS in `core/theme.py` closes most of that gap. If a fully custom front end is needed later, the `core/` folder can stay as the back end behind a FastAPI service.

## 3. How the app is built

All screens are in `app.py`. All logic is in small modules inside `core/`. Screens call the modules, and the modules never draw anything. This keeps the maths easy to test and the screens easy to change.

| File | Job |
|---|---|
| `app.py` | Top bar, every page, the PIN screen |
| `core/theme.py` | Colours, fonts, all CSS, chart styling |
| `core/db.py` | SQLite tables and every query |
| `core/analytics.py` | Totals, trends, budgets, forecast, health score, unusual spends, recurring bills, suggestions |
| `core/importer.py` | Reads bank CSVs with different column layouts |
| `core/categorize.py` | Keyword rules for categories |
| `core/ai.py` | Builds a summary of your numbers and asks the AI model |
| `core/banks.py` | Bank consent layer (sandbox now, licensed partner later) |
| `core/payments.py` | UPI links and QR codes |
| `core/security.py` | PIN hashing and token encryption |
| `core/sample.py` | Fictional demo transactions |
| `tests/test_core.py` | Automated checks |

When you click something, Streamlit runs `app.py` again from the top. It checks the PIN lock, loads your data from SQLite into a Pandas table, runs the functions for the chosen page, draws the result, and writes to the database only when you save something.

## 4. What changed in this version

### 4.1 New top bar

The old bar was a dark strip with radio buttons. The new one follows the blue reference screenshot, in SpendWell's own colours:

- A light blush bar with rounded corners that floats above the page and stays in place while you scroll.
- Logo on the left, page links on the right, in plain dark text.
- The page you are on is bold with a wine underline.
- Five main pages are always visible: Home, Add & Import, Transactions, Budgets, Insights.
- Goals, Pay, Bank Accounts and Assistant are inside a **More** dropdown. When you are on one of them, the dropdown shows that page's name with the underline, so you always know where you are.
- On screens narrower than 1060 px the links fold into a single **Menu** dropdown that lists all nine pages. This stops the bar from overflowing on phones and small laptops.
- The month picker sits next to the Log out button.

The colour theme is unchanged: wine `#2A0A12`, `#4A1220`, `#611B2D`, rose gold `#E3A68F` and blush `#F6DCD3`.

### 4.1b Version 2.1 interface pass

A second pass matched the interface to the reference screenshots for every page:

- The bar is now fully pill-shaped, with a thin vertical mark before the SPENDWELL name, wider link spacing, a dark wine month picker and a dark wine Log out button with an icon.
- The Home health card has a panel under the score: a short status message ("You're on track!") and the change in spending against last month. The two main buttons are wider, so their labels are no longer cut off.
- Page headings share one style: a bold small label, a bold uppercase title and a light italic accent word.
- Cards, alerts, forms, tabs, charts and the chat box share rounded corners and the same dark wine fill. Suggestion tiles are dark with light text.
- Tabs show the active tab in rose with a rose underline. Inputs have a filled background and no outline.
- Charts use the serif font, drop the stray axis and legend titles, and show months as plain labels (the old chart read "2026-10" as a date and drew odd labels like "Oct 1 – Oct 26").

### 4.2 Log out button

There is now a filled wine button with an icon and the words **Log out** in the top-right corner of the bar. It is always visible, on every page. Pressing it clears the session (login state, chat history and any pending payment) and returns you to the PIN screen. Your saved data stays in the database.

### 4.3 Login screen

The PIN screen was restyled to match the reference: a light card with the title "Log in", a PIN field and a button, shown over the dark theme. The same card is used when you first create a PIN.

### 4.4 Insights page (new)

All the smart features are now on one page, and the most useful three also appear on Home. See section 5.

## 5. Smart features

| Feature | How it works | Where to see it |
|---|---|---|
| Financial health score (0 to 100) | Savings rate 40 points, budget discipline 30, spending trend 15, recurring-bill load 15 | Home (ring and breakdown), Insights (ring with four progress bars) |
| Month-end forecast | Spending so far, divided by days passed, times days in the month | Home snapshot, Insights (cards and a chart with a dotted projection line) |
| Safe to spend per day | Money left across all budgets, divided by days left. Needs at least one budget | Home snapshot, Insights |
| Unusual spend alerts | An expense above 2.5 times its category median, at least ₹300, in a category with four or more items | Home alerts, Insights |
| Recurring bills | Same description and a similar amount (within 5%) in two or more months. The next due date is the last date plus one month; bills due within 10 days get a "Due soon" tag | Home snapshot, Insights (full list with due dates) |
| Suggestions | Biggest category, change from last month, overspent budgets, recurring load, in plain sentences | Home, Insights |

Each card on Insights also says in one line how the number was worked out, so a viewer does not have to guess.

New helper functions in `core/analytics.py` support the page: `health_parts`, `cumulative_spend`, `forecast_vs_budget` and `bills_with_due`.

## 6. Pages

| Page | Where | What it does |
|---|---|---|
| Home | Bar | Headline, health ring, income / spent / balance, smart snapshot, alerts, charts, suggestions |
| Add & Import | Bar | Manual entry, CSV import, sample data |
| Transactions | Bar | Search, filter, delete rows, download CSV |
| Budgets | Bar | Monthly limit per category with progress bars and OK / OVER badges |
| Insights | Bar | The smart features in detail |
| Goals | More | Savings targets with the monthly amount needed |
| Pay | More | UPI link and QR code for a payee |
| Bank Accounts | More | Consent flow on a fictional sandbox bank |
| Assistant | More | Chat about your spending |

## 7. Testing

- Thirteen automated tests cover category rules, CSV import (both column layouts and duplicates), totals, budgets, forecast, health score, encryption, PIN hashing, the sandbox bank, goals, UPI link checks, the theme, the new insight helpers, the navigation page list and the CSS hooks for the bar and Log out button.
- All nine pages and both PIN screens were run against a stand-in for Streamlit and finished without errors.
- The bar was previewed in a browser at desktop width and at 760 px. At desktop width the five links, More, month and Log out show; at 760 px the links fold into Menu.

**Not yet done.** The test environment had no internet, so the full app was not run in real Streamlit. Run it once on your machine and click through every page, the More and Menu dropdowns, Log out, and the phone layout before the demo. Section 10 lists what to check.

## 8. Security, bank connection and payments

SpendWell can import real bank data from a CSV, but it cannot connect live to a real bank. In India, live bank data goes through the RBI Account Aggregator framework, and only regulated entities can request it. A student project cannot register as one, so the report and demo should say this clearly.

| Area | What is real | What is simulated or future |
|---|---|---|
| Bank data | CSV import with duplicate protection | Sandbox bank uses fictional transactions; `AAProvider` in `core/banks.py` is the slot for a licensed partner |
| Consent | Request, approve, revoke and delete-data steps work end to end | The approval screen is simulated |
| Payments | UPI link and QR open your own UPI app | SpendWell cannot confirm payment; you press "I have paid" |
| Login | PIN of 6+ characters, scrypt hash, 5 wrong tries lock the session | One user per device; no cloud accounts yet |
| Stored secrets | Consent tokens encrypted with Fernet | Key is in `data/.secret.key` or `SPENDWELL_SECRET` |
| AI privacy | Only summary numbers are sent | Individual transactions are never sent |

The app never asks for or stores a bank password or UPI PIN, never holds money, lets you revoke every bank link and remove its data, and labels demo data as sandbox or sample.

## 9. Limitations and future scope

**Known limitations**

- No live bank connection; real data comes from CSV.
- One user per device; the PIN is a screen lock, not a full account system.
- Free hosting resets the database when the app restarts.
- Categories come from keyword rules, so unusual merchants land in Other until you add keywords.
- UPI payments cannot be confirmed by the app.
- The More and Menu dropdowns are select boxes, so they open a list rather than a hover menu. This is a Streamlit limit.
- The reference screenshot has a search icon; this version does not add a global search. Transaction search is on the Transactions page.

**Future scope**

1. Supabase login and a permanent cloud database (the `user_id` column is already in every table).
2. A licensed Account Aggregator partner behind `AAProvider`.
3. Machine-learning categories trained on your corrections.
4. Monthly PDF or Excel reports and email reminders for bills.
5. A global search box in the top bar.
6. Progressive Web App install on phones.

## 10. Run, deploy and check

```
cd spendwell
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Open http://localhost:8501, create a PIN, then go to Add & Import, Sample data, Load sample data. Optional: set `ANTHROPIC_API_KEY` for the AI assistant. Streamlit 1.50 or newer is needed. Run `pytest` to run the tests.

**Click-through checklist before the demo**

1. The bar shows five links, More, month picker and Log out; the active page is underlined.
2. More opens a list; picking Goals opens the Goals page and the dropdown then reads "Goals".
3. Shrink the window below about 1060 px: the links fold into Menu and Log out stays in the corner.
4. Log out returns to the PIN screen; logging in again brings you back to Home with your data.
5. Insights shows the ring, the forecast chart, safe-to-spend (after you set a budget), unusual spends, recurring bills and suggestions.

**Deploy.** Streamlit Community Cloud is free but forgets the database on restart. Docker on Render or Railway with a persistent disk at `/app/data` keeps the data. Details are in `GUIDE.md`.

## 11. Viva questions and answers

| Question | Short answer |
|---|---|
| Why Streamlit and not Django or React? | It builds a web UI from Python alone, so the time goes into finance logic. The logic sits in `core/`, so the front end can be replaced later. |
| Where is the data stored? | In a SQLite file, `data/spendwell.db`. Each row has a `user_id` so it can move to Supabase later. |
| Is it connected to real banks? | No. Real data comes by CSV. Live access needs a regulated Account Aggregator partner, so a sandbox bank shows the consent flow. |
| How do payments work? | The app builds a standard UPI link or QR. Your own UPI app completes the payment. SpendWell never holds money or sees your PIN. |
| How is the PIN protected? | It is hashed with scrypt and a random salt. Five wrong tries lock the session. |
| What does the AI see? | Only summary numbers: totals, category amounts, budget status and monthly totals. |
| What if there is no API key? | The assistant gives rule-based suggestions computed from your data. |
| How is the health score worked out? | Savings rate 40, budget discipline 30, spending trend 15, recurring-bill load 15. |
| How is the forecast calculated? | Spending so far, divided by days passed, times days in the month. |
| How is "safe to spend per day" worked out? | Money left across your budgets, divided by the days left in the month. |
| How is an unusual spend decided? | It is above 2.5 times its category median, at least ₹300, in a category with four or more items. |
| How are recurring bills found? | Same description and a similar amount in two or more months. |
| How does the navigation fit on small screens? | Five main pages stay in the bar, the rest go in a More dropdown, and below 1060 px everything folds into one Menu dropdown. |
| How does Log out work? | It clears the session (login, chat, pending payment) and shows the PIN screen. The saved data stays. |
| How did you test it? | Thirteen pytest tests on the logic, a run of every page against a stand-in for Streamlit, and a browser preview of the bar. |
| What would you add next? | Supabase login, a licensed bank-data partner, ML categories, reports and a search box in the bar. |
