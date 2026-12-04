"""All finance maths lives here (pure pandas, no Streamlit) so it can be unit-tested."""
import pandas as pd


def filter_month(df: pd.DataFrame, month: str | None) -> pd.DataFrame:
    if not month or df.empty:
        return df
    return df[df["date"].dt.strftime("%Y-%m") == month]


def summary(df: pd.DataFrame) -> dict:
    income = float(df.loc[df["type"] == "income", "amount"].sum())
    expenses = float(df.loc[df["type"] == "expense", "amount"].sum())
    balance = income - expenses
    return {"income": income, "expenses": expenses, "balance": balance,
            "savings_rate": (balance / income * 100) if income > 0 else 0.0}


def by_category(df: pd.DataFrame) -> pd.DataFrame:
    e = df[df["type"] == "expense"]
    return (e.groupby("category")["amount"].sum().sort_values(ascending=False).reset_index())


def monthly(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["month", "income", "expense"])
    m = df.assign(month=df["date"].dt.strftime("%Y-%m")).pivot_table(
        index="month", columns="type", values="amount", aggfunc="sum", fill_value=0).reset_index()
    for col in ("income", "expense"):
        if col not in m:
            m[col] = 0.0
    return m[["month", "income", "expense"]]


def daily_expenses(df: pd.DataFrame) -> pd.DataFrame:
    e = df[df["type"] == "expense"]
    return e.groupby(e["date"].dt.date)["amount"].sum().reset_index(name="amount").rename(columns={"date": "day"})


def budget_status(df: pd.DataFrame, budgets: dict) -> pd.DataFrame:
    """Spend vs limit per budgeted category for the (already month-filtered) df."""
    spent = df[df["type"] == "expense"].groupby("category")["amount"].sum()
    rows = []
    for cat, limit in budgets.items():
        s = float(spent.get(cat, 0.0))
        pct = s / limit * 100 if limit else 0
        rows.append({"category": cat, "limit": limit, "spent": s, "remaining": limit - s, "used_pct": pct,
                     "status": "over" if pct > 100 else "warning" if pct >= 80 else "ok"})
    return pd.DataFrame(rows, columns=["category", "limit", "spent", "remaining", "used_pct", "status"])


def recurring(df: pd.DataFrame, min_months: int = 2) -> pd.DataFrame:
    """Same description + similar amount (±5%) in >= min_months distinct months."""
    e = df[df["type"] == "expense"].copy()
    if e.empty:
        return pd.DataFrame(columns=["description", "avg_amount", "months", "last_date"])
    e["month"] = e["date"].dt.strftime("%Y-%m")
    e["key"] = e["description"].str.lower().str.replace(r"[^a-z ]", "", regex=True).str.strip()
    out = []
    for key, g in e.groupby("key"):
        months = g["month"].nunique()
        if months >= min_months and g["amount"].max() <= g["amount"].min() * 1.05 + 0.01:
            out.append({"description": g["description"].iloc[0], "avg_amount": g["amount"].mean(),
                        "months": months, "last_date": g["date"].max()})
    return pd.DataFrame(out, columns=["description", "avg_amount", "months", "last_date"])


def insights(df: pd.DataFrame, budgets: dict, month: str | None, cur="₹") -> list[str]:
    tips = []
    cur_df = filter_month(df, month)
    s = summary(cur_df)
    if s["income"] > 0:
        r = s["savings_rate"]
        tips.append(f"Savings rate is {r:.0f}% " + ("— on track (20%+ is a common target)." if r >= 20
                    else "— below the common 20% target." if r >= 0 else "— you spent more than you earned."))
    cats = by_category(cur_df)
    if not cats.empty and s["expenses"] > 0:
        top = cats.iloc[0]
        tips.append(f"Biggest category: {top['category']} ({cur}{top['amount']:,.0f}, {top['amount']/s['expenses']*100:.0f}% of spending).")
    if month:
        prev = (pd.Period(month) - 1).strftime("%Y-%m")
        p = summary(filter_month(df, prev))
        if p["expenses"] > 0:
            ch = (s["expenses"] - p["expenses"]) / p["expenses"] * 100
            tips.append(f"Spending is {abs(ch):.0f}% {'higher' if ch > 0 else 'lower'} than {prev}.")
    for _, b in budget_status(cur_df, budgets).iterrows():
        if b["status"] == "over":
            tips.append(f"Over budget on {b['category']} by {cur}{-b['remaining']:,.0f}.")
        elif b["status"] == "warning":
            tips.append(f"{b['category']} budget is {b['used_pct']:.0f}% used.")
    rec = recurring(df)
    if not rec.empty:
        tips.append(f"Recurring charges detected: {cur}{rec['avg_amount'].sum():,.0f}/month across {len(rec)} items.")
    return tips


def _ref_date(month: str | None, today=None):
    """Reference 'today' inside the selected month (clamped to the month)."""
    today = pd.Timestamp(today or pd.Timestamp.today().normalize())
    if not month:
        return today
    start = pd.Period(month).start_time
    end = pd.Period(month).end_time.normalize()
    return min(max(today, start), end), start, end


def forecast(df: pd.DataFrame, month: str | None, today=None) -> dict:
    """Projected month-end spending from the pace so far."""
    if not month:
        return {"spent": 0.0, "projected": 0.0, "days_left": 0}
    ref, start, end = _ref_date(month, today)
    spent = float(filter_month(df, month).query("type == 'expense'")["amount"].sum())
    days_total, elapsed = end.day, max(ref.day, 1)
    return {"spent": spent, "projected": spent / elapsed * days_total, "days_left": days_total - ref.day}


def safe_to_spend(df: pd.DataFrame, budgets: dict, month: str | None, today=None):
    """Remaining total budget per remaining day (None without budgets)."""
    if not budgets or not month:
        return None
    f = forecast(df, month, today)
    spent_budgeted = float(budget_status(filter_month(df, month), budgets)["spent"].sum())
    remaining = sum(budgets.values()) - spent_budgeted
    return max(remaining, 0) / max(f["days_left"], 1)


def anomalies(df: pd.DataFrame) -> pd.DataFrame:
    """Expenses >2.5x their category median (needs 4+ items in the category and amount >= 300)."""
    e = df[df["type"] == "expense"].copy()
    if e.empty:
        return e.assign(typical=[])
    stats = e.groupby("category")["amount"].agg(["median", "count"])
    e = e.join(stats, on="category")
    out = e[(e["count"] >= 4) & (e["amount"] > 2.5 * e["median"]) & (e["amount"] >= 300)]
    return out.rename(columns={"median": "typical"})[["date", "description", "amount", "category", "typical"]]


def upcoming_bills(df: pd.DataFrame, today=None, within_days: int = 10) -> pd.DataFrame:
    """Recurring charges expected within the next N days (last date + 1 month)."""
    today = pd.Timestamp(today or pd.Timestamp.today().normalize())
    rec = recurring(df)
    if rec.empty:
        return rec.assign(due=[])
    rec = rec.assign(due=rec["last_date"] + pd.DateOffset(months=1))
    return rec[(rec["due"] >= today) & (rec["due"] <= today + pd.Timedelta(days=within_days))].sort_values("due")


def health_score(df: pd.DataFrame, budgets: dict, month: str | None) -> tuple[int, list[str]]:
    """0-100 score: savings (40) + budget discipline (30) + spending trend (15) + recurring load (15)."""
    cur = filter_month(df, month)
    s = summary(cur)
    notes, score = [], 0.0
    sav = max(0.0, min(s["savings_rate"] / 20, 1)) * 40 if s["income"] > 0 else 0
    score += sav
    notes.append(f"Savings: {sav:.0f}/40")
    bs = budget_status(cur, budgets)
    bud = 15.0 if bs.empty else 30 * (1 - (bs["status"] == "over").mean())
    score += bud
    notes.append(f"Budget discipline: {bud:.0f}/30")
    trend = 15.0
    if month:
        p = summary(filter_month(df, (pd.Period(month) - 1).strftime("%Y-%m")))
        if p["expenses"] > 0 and s["expenses"] > p["expenses"]:
            trend = max(0.0, 15 * (1 - (s["expenses"] / p["expenses"] - 1) * 2))
    score += trend
    notes.append(f"Spending trend: {trend:.0f}/15")
    rec = recurring(df)
    load = (rec["avg_amount"].sum() / s["income"]) if s["income"] > 0 and not rec.empty else 0
    rl = 15.0 if load <= 0.15 else max(0.0, 15 * (1 - (load - 0.15) / 0.35))
    score += rl
    notes.append(f"Recurring load: {rl:.0f}/15")
    return int(round(score)), notes


def health_parts(notes: list[str]) -> list[tuple[str, int, int]]:
    """Turn the score notes ("Savings: 32/40") into (label, points, maximum) rows for display."""
    import re
    rows = []
    for n in notes:
        m = re.match(r"(.+?):\s*(\d+)/(\d+)", n)
        if m:
            rows.append((m.group(1), int(m.group(2)), int(m.group(3))))
    return rows


def cumulative_spend(df: pd.DataFrame, month: str | None) -> pd.DataFrame:
    """Running total of spending by day for the month (used to draw the forecast line)."""
    daily = daily_expenses(filter_month(df, month))
    if daily.empty:
        return daily.assign(total=[])
    daily = daily.sort_values("day").reset_index(drop=True)
    return daily.assign(total=daily["amount"].cumsum())


def forecast_vs_budget(fc: dict, budgets: dict):
    """Compare the projected month-end spending with the sum of all budgets. None when no budgets are set."""
    limit = float(sum(budgets.values())) if budgets else 0.0
    if limit <= 0:
        return None
    return {"limit": limit, "diff": fc["projected"] - limit, "over": fc["projected"] > limit}


def bills_with_due(df: pd.DataFrame, today=None, near_days: int = 10) -> pd.DataFrame:
    """Every recurring bill with its next expected date and a flag for bills due soon."""
    today = pd.Timestamp(today or pd.Timestamp.today().normalize())
    rec = recurring(df)
    cols = ["description", "avg_amount", "months", "last_date", "due", "soon"]
    if rec.empty:
        return pd.DataFrame(columns=cols)
    rec = rec.assign(due=rec["last_date"] + pd.DateOffset(months=1))
    rec["soon"] = (rec["due"] >= today) & (rec["due"] <= today + pd.Timedelta(days=near_days))
    return rec.sort_values("due").reset_index(drop=True)[cols]


def spend_change(df: pd.DataFrame, month: str | None):
    """Percent change in spending against the month before. None when there is nothing to compare."""
    if not month:
        return None
    cur = summary(filter_month(df, month))["expenses"]
    prev = summary(filter_month(df, (pd.Period(month) - 1).strftime("%Y-%m")))["expenses"]
    if prev <= 0:
        return None
    return (cur - prev) / prev * 100
