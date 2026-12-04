"""SpendWell - AI-powered personal finance tracker (Streamlit)."""
from datetime import date, datetime

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go_fig
import streamlit as st

from core import ai, analytics as an, banks, db, payments, security, theme
from core.categorize import EXPENSE_CATEGORIES, INCOME_CATEGORIES, categorize
from core.importer import parse_statement
from core.sample import generate

CUR = "₹"
USER = "local"  # replace with the Supabase user id after adding cloud login
MAX_ATTEMPTS = 5

st.set_page_config(page_title="SpendWell", layout="wide", initial_sidebar_state="collapsed")
st.markdown(theme.css(), unsafe_allow_html=True)
db.init_db()


# ---------- small UI helpers ----------
PRIMARY = ["Home", "Add & Import", "Transactions", "Budgets", "Insights"]   # always visible in the bar
MORE = ["Goals", "Pay", "Bank Accounts", "Assistant"]                       # tucked into the "More" dropdown
PAGES = PRIMARY + MORE


def fmt(x):
    return f"{CUR}{x:,.0f}"


def card(label, value, sub=""):
    return (f'<div class="sw-card"><div class="bar"></div><div class="lbl">{label}</div>'
            f'<div class="val">{value}</div><div class="sub">{sub}&nbsp;</div></div>')


def alert(msg, level="ok", serif=False):
    cls = ("" if level == "ok" else level) + (" serif" if serif else "")
    st.markdown(f'<div class="sw-alert {cls}">{msg}</div>', unsafe_allow_html=True)


def bar(pct):
    st.markdown(f'<div class="sw-bar {"over" if pct > 100 else ""}"><div style="width:{min(max(pct, 0), 100):.0f}%"></div></div>',
                unsafe_allow_html=True)


def section(label, number=""):
    n = f"<b>{number}</b> &nbsp;" if number else ""
    st.markdown(f'<div class="sw-eyebrow sec">{n}{label}</div>', unsafe_allow_html=True)


def heading(eyebrow, title, sub=""):
    """title may contain <em>italic accent</em>."""
    st.markdown(f'<div class="sw-eyebrow pg">{eyebrow}</div><h1 class="sw-title">{title}</h1>'
                f'<p class="sw-sub">{sub}</p>', unsafe_allow_html=True)


def chart(fig, height=340):
    st.plotly_chart(theme.style_fig(fig, height), width="stretch")


def go(page_name):
    st.session_state["nav"] = page_name


LOGO = '<div class="sw-logo"><i></i>SpendWell</div>'
BADGE_SVG = ('<svg class="sw-badge-round" viewBox="0 0 100 100"><defs><path id="c" d="M50,50 m-38,0 a38,38 0 1,1 76,0 a38,38 0 1,1 -76,0"/></defs>'
             '<circle cx="50" cy="50" r="48" fill="#2A0A12" stroke="#E3A68F" stroke-opacity=".5"/>'
             '<text font-size="8.6" letter-spacing="2.2" fill="#E3A68F" font-family="Jost, sans-serif"><textPath href="#c">'
             'MONEY, WELL SPENT &#8226; SPENDWELL &#8226; </textPath></text><circle cx="50" cy="50" r="4" fill="#E3A68F"/></svg>')


PIG_SVG = ('<svg viewBox="0 0 64 64"><path d="M50 26c-1-5-5-9-10-10v-4l-5 3c-2-1-4-1-6-1-9 0-17 6-17 15 0 5 2 8 6 11v8h7v-4h8v4h7v-8c3-1 5-3 6-6h4v-8h-4zM41 30a2 2 0 1 1 0-4 2 2 0 0 1 0 4z"/>'
           '<rect x="26" y="6" width="10" height="3" rx="1.5"/></svg>')
BARS_SVG = '<svg viewBox="0 0 64 64"><rect x="8" y="38" width="12" height="18" rx="2"/><rect x="26" y="26" width="12" height="30" rx="2"/><rect x="44" y="12" width="12" height="44" rx="2"/></svg>'
TREND_SVG = '<svg viewBox="0 0 24 24"><polyline points="3,17 9,11 13,15 21,6"/><polyline points="15,6 21,6 21,12"/></svg>'


def ring(score):
    c = 2 * 3.14159 * 54
    return (f'<div class="sw-ring"><svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="54" fill="none" stroke="rgba(246,220,211,.14)" stroke-width="5"/>'
            f'<circle cx="60" cy="60" r="54" fill="none" stroke="#E3A68F" stroke-width="5" stroke-linecap="round" '
            f'stroke-dasharray="{c * (score or 0) / 100:.1f} {c:.1f}"/></svg>'
            f'<div class="num">{score if score is not None else "—"}<small>OUT OF 100</small></div></div>')


# ---------- app lock (PIN) ----------
def gate():
    stored = db.get_setting("pin_hash", USER)
    if st.session_state.get("auth"):
        return
    st.markdown(LOGO.replace('class="sw-logo"', 'class="sw-logo light"'), unsafe_allow_html=True)
    st.markdown(f"""<div class="sw-hero"><div>
      <div class="sw-eyebrow">Private &amp; secure</div>
      <div class="sw-display">Your money,<span class="big">Well</span><em>spent.</em></div>
      <p class="sw-lead">A calm place to track spending, set budgets and get clear suggestions. Your data stays on your device,
      protected by a PIN.</p></div><div class="sw-arch">{BADGE_SVG}<div class="lbl">Welcome</div>{ring(None)}
      <div class="verdict">Unlock to continue</div></div></div>""", unsafe_allow_html=True)
    with st.container(key="loginwrap"):
        if not stored:
            st.markdown('<div class="sw-login-title">Create your PIN</div>'
                        '<div class="sw-login-sub">This locks the app on this device. Use at least 6 characters.</div>', unsafe_allow_html=True)
            with st.form("setpin"):
                a = st.text_input("New PIN", type="password")
                b = st.text_input("Confirm PIN", type="password")
                if st.form_submit_button("Create PIN & continue", type="primary"):
                    if len(a) < 6 or a != b:
                        st.error("PINs must match and be at least 6 characters.")
                    else:
                        db.set_setting("pin_hash", security.hash_pin(a), USER)
                        st.session_state.auth = True
                        st.rerun()
        else:
            st.markdown('<div class="sw-login-title">Log in</div>'
                        '<div class="sw-login-sub">Enter your PIN to open SpendWell.</div>', unsafe_allow_html=True)
            fails = st.session_state.get("fails", 0)
            if fails >= MAX_ATTEMPTS:
                st.error("Too many wrong attempts. Restart the app to try again.")
            else:
                with st.form("login"):
                    p = st.text_input("PIN", type="password")
                    if st.form_submit_button("Log in", type="primary"):
                        if security.verify_pin(p, stored):
                            st.session_state.auth = True
                            st.session_state.fails = 0
                            st.rerun()
                        else:
                            st.session_state.fails = fails + 1
                            st.error(f"Wrong PIN ({MAX_ATTEMPTS - fails - 1} attempts left).")
    st.stop()


gate()

df = db.get_transactions(USER)
budgets = db.get_budgets(USER)

# ---------- top bar ----------
st.session_state.setdefault("nav", "Home")
months = sorted(df["date"].dt.strftime("%Y-%m").unique(), reverse=True) if not df.empty else []


def pick_more():
    """The More dropdown chose a page: go there, then clear the box so it shows 'More' again."""
    choice = st.session_state.get("more_sel")
    if choice:
        st.session_state["nav"] = choice
    st.session_state["more_sel"] = None


def pick_menu():
    st.session_state["nav"] = st.session_state["menu_sel"]


def log_out():
    for k in ("auth", "chat", "pay"):
        st.session_state.pop(k, None)
    st.session_state["nav"] = "Home"


current = st.session_state["nav"]
st.session_state["menu_sel"] = current          # keep the small-screen menu in step with the page
with st.container(key="topbar"):  # floating bar: logo | page links + More | (Menu on phones) | month | Log out
    c_logo, c_links, c_menu, c_month, c_out = st.columns([2.2, 7.0, 1.0, 1.5, 1.5], vertical_alignment="center")
    c_logo.markdown(LOGO, unsafe_allow_html=True)
    with c_links.container(key="nav_links"):
        cols = st.columns([0.8, 1.45, 1.3, 1.0, 1.0, 0.9], vertical_alignment="center")   # one width per link, plus More
        for col, name in zip(cols, PRIMARY):
            col.button(name, key=f"nav_{name}", type="primary" if name == current else "tertiary", on_click=go, args=(name,))
        with cols[-1].container(key="more_active" if current in MORE else "more_wrap"):
            st.selectbox("More pages", MORE, index=None, key="more_sel", on_change=pick_more, label_visibility="collapsed",
                         placeholder=f"{current} ▾" if current in MORE else "More ▾")
    with c_menu.container(key="menu_wrap"):
        st.selectbox("Menu", PAGES, key="menu_sel", on_change=pick_menu, label_visibility="collapsed")
    with c_month.container(key="month_wrap"):
        month = st.selectbox("Month", months, label_visibility="collapsed") if months else None
    with c_out.container(key="logout"):
        st.button("Log out", key="logout_btn", icon=":material/logout:", on_click=log_out, help="Lock SpendWell and return to the PIN screen")


# ---------- pages ----------

def smart_cards(fc, safe, bills, s):
    """Three small cards used on Home: month-end forecast, safe to spend per day, recurring bills."""
    pace = (f"At this pace you will spend {fmt(fc['projected'])} by month end." if fc["spent"] > 0
            else "No spending recorded for this month yet.")
    sub = f"{fc['days_left']} days left in the month"
    safe_val = fmt(safe) if safe is not None else "Set a budget"
    safe_why = ("Money left in your budgets, divided by the days left." if safe is not None
                else "Add at least one monthly budget to see this number.")
    if bills.empty:
        b_val, b_sub, b_why = "None yet", "&nbsp;", "A bill shows up here once the same charge appears in two months."
    else:
        soon = bills[bills["soon"]]
        b_val = fmt(bills["avg_amount"].sum())
        b_sub = f"{len(bills)} bills each month"
        b_why = (f"Next: {soon.iloc[0]['description']} around {soon.iloc[0]['due']:%d %b}." if not soon.empty
                 else "None of them is due in the next 10 days.")
    def one(label, val, subtext, why):
        return (f'<div class="sw-card"><div class="bar"></div><div class="lbl">{label}</div><div class="val">{val}</div>'
                f'<div class="sub">{subtext}</div><div class="why">{why}</div></div>')
    return (one("Month-end forecast", fmt(fc["projected"]), sub, pace)
            + one("Safe to spend per day", safe_val, "from your budgets", safe_why)
            + one("Recurring bills", b_val, b_sub, b_why))


def page_home():
    cur = an.filter_month(df, month)
    s = an.summary(cur)
    fc = an.forecast(df, month)
    has = not df.empty
    score, notes = an.health_score(df, budgets, month) if has else (None, [])
    sts = an.safe_to_spend(df, budgets, month) if has else None
    verdict = "" if score is None else "Strong" if score >= 75 else "Steady" if score >= 50 else "Needs care"
    chg = an.spend_change(df, month) if has else None
    msg, msg_sub = (("You're on track!", "Keep going with your spending habits.") if score is not None and score >= 75 else
                    ("Doing okay.", "A few small changes can lift your score.") if score is not None and score >= 50 else
                    ("Needs attention.", "Look at your budgets and biggest expenses.") if score is not None else
                    ("Add data to begin.", "Load sample data or add a transaction."))
    chg_txt = "—" if chg is None else f"{chg:+.0f}%"
    panel = (f'<div class="sw-panel"><div class="half">{PIG_SVG}<div><b>{msg}</b><small>{msg_sub}</small></div></div>'
             f'<div class="half">{BARS_SVG}<div><b>{chg_txt}</b><small>spending vs last month</small></div></div></div>')
    trend = TREND_SVG if score is not None and score >= 50 else ""

    st.markdown(f"""<div class="sw-hero"><div>
      <div class="sw-eyebrow">Personal finance · Budgets · Insights</div>
      <div class="sw-display">Your money,<span class="big">Well</span><em>spent.</em></div>
      <p class="sw-lead">See where every rupee goes, stay inside your budgets and get plain-language suggestions to save more.</p>
      <div class="sw-tags">Track &nbsp;·&nbsp; Plan &nbsp;·&nbsp; Improve</div></div>
      <div class="sw-arch">{BADGE_SVG}<div class="lbl">Financial health</div>{ring(score)}
      <div class="verdict">{verdict or "Add data to begin"}{trend}</div>{panel}</div></div>""", unsafe_allow_html=True)
    b1, b2, _ = st.columns([1.7, 1.7, 3.2])
    b1.button("Add transaction", type="primary", on_click=go, args=("Add & Import",))
    b2.button("Ask the assistant", on_click=go, args=("Assistant",))

    if not has:
        alert("No data yet. Use <b>Add &amp; Import</b> to add a transaction, import a CSV or load sample data.")
    else:
        kept = f"You kept <em>{s['savings_rate']:.0f}%</em> of what you earned." if s["income"] > 0 else \
            f"You have spent <em>{fmt(s['expenses'])}</em> so far."
        tips = an.insights(df, budgets, month, CUR)
        section("This month", "01")
        st.markdown(f"""<div class="sw-about"><div><h2 class="sw-h">{kept}</h2>
          <p class="sw-sub">{tips[0] if tips else "Keep adding transactions to unlock suggestions."}</p></div>
          <div class="sw-cards">{card("Income", fmt(s["income"]))}{card("Spent", fmt(s["expenses"]), f"Projected {fmt(fc['projected'])}")}
          {card("Balance", fmt(s["balance"]), f"{fc['days_left']} days left")}</div></div>""", unsafe_allow_html=True)

        section("Smart snapshot", "02")
        st.markdown(f'<div class="sw-smart">{smart_cards(fc, sts, an.bills_with_due(df), s)}</div>', unsafe_allow_html=True)
        st.button("Open all insights  →", on_click=go, args=("Insights",), key="home_to_insights")

        flags = []
        for b in an.budget_status(cur, budgets).itertuples():
            if b.status == "over":
                flags.append((f"<b>Over budget</b> · {b.category}: {fmt(b.spent)} of {fmt(b.limit)}", "bad"))
            elif b.status == "warning":
                flags.append((f"{b.category} budget is {b.used_pct:.0f}% used", "warn"))
        for a in an.anomalies(cur).head(3).itertuples():
            flags.append((f"Unusual spend · {a.description} {fmt(a.amount)} (typical for {a.category}: {fmt(a.typical)})", "warn"))
        for u in an.upcoming_bills(df).itertuples():
            flags.append((f"Upcoming bill · {u.description} ~{fmt(u.avg_amount)} around {u.due:%d %b}", "ok"))
        if flags:
            section("Needs your attention", "03")
            for msg, lvl in flags:
                alert(msg, lvl, serif=True)

        section("Where your money went", "04")
        l, r = st.columns(2)
        cats = an.by_category(cur)
        if not cats.empty:
            with l:
                chart(px.pie(cats, names="category", values="amount", hole=0.6, title="By category"))
        with r:
            fig = px.bar(an.monthly(df), x="month", y=["income", "expense"], barmode="group", title="Income vs spending")
            fig.update_xaxes(type="category")
            chart(fig)
        daily = an.daily_expenses(cur)
        if not daily.empty:
            chart(px.area(daily, x="day", y="amount", title="Day by day"), 280)

        if len(tips) > 1:
            section("Suggestions for you", "05")
            tiles = "".join(f'<div class="sw-tile"><div class="n">{i:02d}</div><p>{t}</p></div>' for i, t in enumerate(tips[1:5], 1))
            st.markdown(f'<div class="sw-tiles">{tiles}</div>', unsafe_allow_html=True)
        with st.expander("How is the health score calculated?"):
            for n in notes:
                st.write("•", n)

    section("How SpendWell works")
    steps = [("Add", "Log cash spends or import a bank statement."), ("Sort", "Transactions are categorised automatically."),
             ("Budget", "Set limits and get early warnings."), ("Review", "Charts and a monthly health score."),
             ("Improve", "Plain-language suggestions and goals.")]
    st.markdown('<div class="sw-steps">' + "".join(
        f'<div class="sw-step"><div class="n">{i:02d}</div><h4>{t}</h4><p>{d}</p></div>' for i, (t, d) in enumerate(steps, 1)) + '</div>',
        unsafe_allow_html=True)
    st.markdown('<div class="sw-cta"><div class="sw-eyebrow" style="margin-top:0">Ready when you are</div>'
                '<h2 class="sw-h" style="margin:0">Ready to <em>spend well?</em></h2></div>', unsafe_allow_html=True)


def page_insights():
    heading("Understand", "Smart <em>insights</em>", "What your numbers mean this month, in plain words.")
    if df.empty:
        alert("No data yet. Add transactions or load the sample data from <b>Add &amp; Import</b>.")
        return
    cur = an.filter_month(df, month)
    s = an.summary(cur)
    fc = an.forecast(df, month)
    score, notes = an.health_score(df, budgets, month)
    verdict = "Strong" if score >= 75 else "Steady" if score >= 50 else "Needs care"

    # 1. health score
    section("Financial health score", "01")
    l, r = st.columns([1, 1.6], vertical_alignment="center")
    l.markdown(f'<div class="sw-arch" style="padding-top:1.6rem"><div class="lbl">{month or "All time"}</div>{ring(score)}'
               f'<div class="verdict">{verdict}</div></div>', unsafe_allow_html=True)
    with r:
        st.markdown('<p class="sw-sub">The score adds up four parts: savings rate (40 points), budget discipline (30), '
                    'spending trend compared with last month (15) and how much of your income goes to recurring bills (15).</p>',
                    unsafe_allow_html=True)
        for label, pts, top in an.health_parts(notes):
            st.markdown(f'<div class="sw-score-row"><span>{label}</span><b>{pts} of {top}</b></div>', unsafe_allow_html=True)
            bar(pts / top * 100)

    # 2. forecast
    section("Month-end forecast", "02")
    fvb = an.forecast_vs_budget(fc, budgets)
    a, b, c = st.columns(3)
    a.markdown(card("Spent so far", fmt(fc["spent"]), f"{fc['days_left']} days left"), unsafe_allow_html=True)
    b.markdown(card("Projected by month end", fmt(fc["projected"]), "spending so far ÷ days passed × days in month"), unsafe_allow_html=True)
    if fvb:
        c.markdown(card("Against your budgets", fmt(abs(fvb["diff"])), ("over the total limit" if fvb["over"] else "under the total limit")),
                   unsafe_allow_html=True)
    else:
        c.markdown(card("Against your budgets", "No budget", "set one on the Budgets page"), unsafe_allow_html=True)
    cum = an.cumulative_spend(df, month)
    if not cum.empty:
        end = pd.Period(month).end_time.normalize()
        fig = go_fig.Figure()
        fig.add_trace(go_fig.Scatter(x=cum["day"], y=cum["total"], mode="lines+markers", name="Spent so far"))
        fig.add_trace(go_fig.Scatter(x=[cum["day"].iloc[-1], end.date()], y=[cum["total"].iloc[-1], fc["projected"]],
                                     mode="lines", line=dict(dash="dot"), name="Projected"))
        fig.update_layout(title="Spending through the month")
        chart(fig, 300)

    # 3. safe to spend
    section("Safe to spend per day", "03")
    sts = an.safe_to_spend(df, budgets, month)
    if sts is None:
        alert("This needs at least one budget. Set limits on the <b>Budgets</b> page and the daily amount will appear here.", "warn")
    else:
        st.markdown(f'<div class="sw-cards">{card("Per day", fmt(sts), "until the month ends")}</div>', unsafe_allow_html=True)
        st.caption("Calculated as the money left across your budgets divided by the days left in the month.")

    # 4. unusual spends
    section("Unusual spends", "04")
    odd = an.anomalies(cur)
    if odd.empty:
        alert("Nothing unusual this month.")
    else:
        for a_ in odd.itertuples():
            alert(f"<b>{a_.description}</b> · {fmt(a_.amount)} on {a_.date:%d %b}. A normal {a_.category} spend is about {fmt(a_.typical)}.", "warn")
    st.caption("A spend is flagged when it is above 2.5 times its category median, at least ₹300, in a category with four or more items.")

    # 5. recurring bills
    section("Recurring bills", "05")
    bills = an.bills_with_due(df)
    if bills.empty:
        alert("No recurring bills found yet. A bill is detected when the same description and a similar amount appear in two or more months.")
    else:
        rows = "".join(
            f"<li><span>{r.description}" + (' &nbsp;<span class="sw-badge dark">Due soon</span>' if r.soon else "")
            + f"</span><span>{fmt(r.avg_amount)} · next around {r.due:%d %b}</span></li>" for r in bills.itertuples())
        st.markdown(f'<ul class="sw-list">{rows}</ul>', unsafe_allow_html=True)
        st.caption(f"Together these take about {fmt(bills['avg_amount'].sum())} a month.")

    # 6. suggestions
    section("Suggestions", "06")
    tips = an.insights(df, budgets, month, CUR)
    if tips:
        st.markdown('<div class="sw-tiles">' + "".join(f'<div class="sw-tile"><div class="n">{i:02d}</div><p>{t}</p></div>'
                    for i, t in enumerate(tips, 1)) + '</div>', unsafe_allow_html=True)
    else:
        alert("Keep adding transactions to get suggestions.")


def page_add():
    heading("Record", "Add &amp; <em>import</em>", "Record cash spends, import a bank statement, or try sample data.")
    t1, t2, t3 = st.tabs(["Manual entry", "Import CSV", "Sample data"])
    with t1:
        with st.form("add", clear_on_submit=True):
            a, b = st.columns(2)
            kind = a.radio("Type", ["expense", "income"], horizontal=True)
            d = b.date_input("Date", date.today())
            desc = st.text_input("Description", placeholder="e.g. Swiggy dinner")
            amt = st.number_input("Amount", min_value=0.0, step=10.0)
            cat = st.selectbox("Category", ["Auto"] + EXPENSE_CATEGORIES + INCOME_CATEGORIES)
            if st.form_submit_button("Save transaction", type="primary"):
                if not desc.strip() or amt <= 0:
                    st.error("Enter a description and an amount greater than 0.")
                else:
                    final = categorize(desc, kind) if cat == "Auto" else cat
                    ins, _ = db.add_transactions([dict(date=d, description=desc, amount=amt, type=kind,
                                                       category=final, source="manual")], USER)
                    if ins:
                        st.success(f"Saved under {final}.")
                        st.rerun()
                    else:
                        st.warning("Duplicate transaction, skipped.")
    with t2:
        st.caption("Needs Date + Description/Narration + either Amount (negative = expense) or Debit/Credit columns.")
        up = st.file_uploader("Bank statement CSV", type="csv")
        if up:
            try:
                parsed = parse_statement(up)
                st.dataframe(parsed.head(50), width="stretch")
                st.caption(f"{len(parsed)} valid rows · {parsed.attrs.get('skipped_invalid', 0)} invalid rows ignored.")
                if st.button("Import these transactions", type="primary"):
                    ins, dup = db.add_transactions(parsed.to_dict("records"), USER)
                    st.success(f"Imported {ins}, skipped {dup} duplicates.")
                    st.rerun()
            except Exception as e:
                st.error(f"Could not read file: {e}")
    with t3:
        st.write("Load fictional data to explore the app.")
        c1, c2 = st.columns(2)
        if c1.button("Load sample data", type="primary"):
            ins, _ = db.add_transactions(generate(), USER)
            st.success(f"Loaded {ins} sample transactions.")
            st.rerun()
        if c2.button("Delete ALL my transactions"):
            db.clear_transactions(USER)
            st.rerun()


def page_transactions():
    heading("Ledger", "Your <em>transactions</em>", "Search, filter, clean up and export.")
    if df.empty:
        alert("Nothing here yet.")
        return
    f1, f2, f3 = st.columns(3)
    q = f1.text_input("Search")
    typ = f2.selectbox("Type", ["all", "income", "expense"])
    cat = f3.selectbox("Category", ["all"] + sorted(df["category"].unique()))
    v = df.copy()
    if q:
        v = v[v["description"].str.contains(q, case=False, na=False)]
    if typ != "all":
        v = v[v["type"] == typ]
    if cat != "all":
        v = v[v["category"] == cat]
    v = v.assign(delete=False)
    edited = st.data_editor(v, width="stretch", hide_index=True, disabled=[c for c in v.columns if c != "delete"],
                            column_config={"date": st.column_config.DateColumn("Date"),
                                           "amount": st.column_config.NumberColumn("Amount", format=f"{CUR}%.0f")})
    ids = edited.loc[edited["delete"], "id"].tolist()
    c1, c2 = st.columns([1, 4])
    if ids and c1.button(f"Delete {len(ids)} selected"):
        db.delete_transactions(ids, USER)
        st.rerun()
    c2.download_button("Download CSV", df.to_csv(index=False), "spendwell_transactions.csv", "text/csv")


def page_budgets():
    heading("Plan", "Monthly <em>budgets</em>", "Set limits per category and get alerts before you overspend.")
    with st.form("budget"):
        cols = st.columns(3)
        new = {c: cols[i % 3].number_input(c, min_value=0.0, step=500.0, value=float(budgets.get(c, 0.0)))
               for i, c in enumerate(EXPENSE_CATEGORIES)}
        if st.form_submit_button("Save budgets", type="primary"):
            for c, val in new.items():
                db.set_budget(c, val, USER)
            st.success("Budgets saved.")
            st.rerun()
    bs = an.budget_status(an.filter_month(df, month), budgets)
    if bs.empty:
        alert("Set a limit above (0 means no budget).")
    for r in bs.itertuples():
        badge = '<span class="sw-badge dark">OVER</span>' if r.status == "over" else '<span class="sw-badge">OK</span>'
        st.markdown(f"**{r.category}** &nbsp;{badge} &nbsp; {fmt(r.spent)} / {fmt(r.limit)} ({r.used_pct:.0f}%)",
                    unsafe_allow_html=True)
        bar(r.used_pct)


def page_goals():
    heading("Save", "Savings <em>goals</em>", "Save for what matters and see how much to set aside each month.")
    with st.form("goal", clear_on_submit=True):
        a, b, c = st.columns([2, 1, 1])
        name = a.text_input("Goal", placeholder="e.g. New laptop")
        target = b.number_input("Target amount", min_value=0.0, step=1000.0)
        dl = c.date_input("Target date", date.today().replace(year=date.today().year + 1))
        if st.form_submit_button("Add goal", type="primary"):
            if name.strip() and target > 0:
                db.add_goal(name, target, dl, USER)
                st.rerun()
            else:
                st.error("Enter a goal name and a target above 0.")
    goals = db.get_goals(USER)
    if goals.empty:
        alert("No goals yet. Add one above.")
    for g in goals.itertuples():
        pct = g.saved / g.target * 100
        st.markdown(f"**{g.name}** — {fmt(g.saved)} of {fmt(g.target)} ({pct:.0f}%)")
        bar(pct)
        info = ""
        if g.deadline:
            months_left = max((pd.Timestamp(g.deadline).year - date.today().year) * 12
                              + pd.Timestamp(g.deadline).month - date.today().month, 1)
            info = f"Save about {fmt(max(g.target - g.saved, 0) / months_left)}/month to finish by {g.deadline}."
        st.caption(info)
        c1, c2, c3 = st.columns([1, 1, 4])
        amt = c1.number_input("Add", min_value=0.0, step=500.0, key=f"amt{g.id}", label_visibility="collapsed")
        if c2.button("Add savings", key=f"add{g.id}") and amt > 0:
            db.contribute_goal(g.id, amt, USER)
            st.rerun()
        if c3.button("Delete goal", key=f"del{g.id}"):
            db.delete_goal(g.id, USER)
            st.rerun()


def page_pay():
    heading("Pay", "Pay with <em>UPI</em>", "Opens your own UPI app. SpendWell never holds money or sees your UPI PIN.")
    with st.form("pay"):
        a, b = st.columns(2)
        vpa = a.text_input("Payee UPI ID", placeholder="name@bank")
        payee = b.text_input("Payee name")
        c, d = st.columns(2)
        amt = c.number_input("Amount", min_value=0.0, step=50.0)
        cat = d.selectbox("Category", EXPENSE_CATEGORIES)
        note = st.text_input("Note (optional)")
        go = st.form_submit_button("Create payment link", type="primary")
    if go:
        try:
            st.session_state.pay = dict(link=payments.upi_link(vpa, payee, amt, note), payee=payee,
                                        amt=amt, cat=cat, note=note)
        except ValueError as e:
            st.session_state.pay = None
            st.error(str(e))
    p = st.session_state.get("pay")
    if p:
        st.link_button("Open in UPI app", p["link"], type="primary")
        svg = payments.qr_svg(p["link"])
        if svg:
            st.markdown(f'<div class="sw-card" style="display:inline-block">{svg}</div>', unsafe_allow_html=True)
            st.caption("Or scan this QR with any UPI app.")
        st.caption("SpendWell cannot see whether the payment succeeded. Record it after you have paid.")
        if st.button("I have paid — record this expense"):
            db.add_transactions([dict(date=date.today(), description=f"UPI to {p['payee']}" + (f" - {p['note']}" if p['note'] else ""),
                                      amount=p["amt"], type="expense", category=p["cat"], source="upi")], USER)
            st.session_state.pay = None
            st.success("Recorded.")
            st.rerun()


def page_banks():
    heading("Connect", "Bank <em>accounts</em>", "Link accounts with your consent. You can revoke access and delete the data at any time.")
    alert("<b>How this works:</b> in India, live bank data is shared through the RBI Account Aggregator framework, "
          "and only regulated partners can request it. SpendWell never asks for your bank password. "
          "This build runs in <b>sandbox mode</b> with a fictional bank so you can try the full consent flow.", "warn")
    sb = banks.get_provider("sandbox")
    with st.form("link"):
        bank = st.selectbox("Choose a sandbox bank", sb.banks)
        if st.form_submit_button("Request consent", type="primary"):
            db.add_link("sandbox", bank, security.encrypt(sb.create_consent(bank)), "PENDING", USER)
            st.rerun()
    links = db.get_links(USER)
    if links.empty:
        alert("No linked accounts yet.")
    for l in links.itertuples():
        badge = {"ACTIVE": "", "PENDING": " dark", "REVOKED": " dark"}.get(l.status, "")
        st.markdown(f"**{l.bank_name}** &nbsp;<span class='sw-badge{badge}'>{l.status}</span> "
                    f"&nbsp; last sync: {l.last_sync or 'never'}", unsafe_allow_html=True)
        c1, c2, c3 = st.columns([1.3, 1, 1.3])
        if l.status == "PENDING" and c1.button("Approve (simulated consent screen)", key=f"ap{l.id}"):
            db.update_link(l.id, USER, status="ACTIVE")
            st.rerun()
        if l.status == "ACTIVE" and c1.button("Sync transactions", key=f"sy{l.id}"):
            rows = sb.fetch(security.decrypt(l.consent_enc))
            ins, dup = db.add_transactions(rows, USER)
            db.update_link(l.id, USER, last_sync=datetime.now().strftime("%Y-%m-%d %H:%M"))
            st.success(f"{ins} new, {dup} already present.")
            st.rerun()
        if l.status != "REVOKED" and c2.button("Revoke consent", key=f"rv{l.id}"):
            db.update_link(l.id, USER, status="REVOKED")
            st.rerun()
        if c3.button("Remove link & its data", key=f"rm{l.id}"):
            db.delete_by_source("bank:sandbox", USER)
            db.delete_link(l.id, USER)
            st.rerun()
    with st.expander("Going live with real banks"):
        st.write("Partner with a regulated Account Aggregator FIU, implement `AAProvider` in `core/banks.py` "
                 "(consent request, signed callback, encrypted data fetch), and keep consents revocable. "
                 "Until then, use CSV statement import for real data.")


def page_assistant():
    heading("Ask", "Your <em>assistant</em>", "Ask about your spending. It reads summaries of your numbers, not individual transactions.")
    if not ai.ai_available():
        alert("No <code>ANTHROPIC_API_KEY</code> set. Answers will be rule-based suggestions until you add one.", "warn")
    st.session_state.setdefault("chat", [])
    for m in st.session_state.chat:
        st.chat_message(m["role"]).write(m["content"])
    p = st.chat_input("e.g. Where am I overspending? How can I save ₹3000 more?")
    if p:
        if df.empty:
            st.warning("Add transactions first.")
            return
        st.chat_message("user").write(p)
        with st.spinner("Thinking..."):
            ans = ai.ask(p, df, budgets, month, st.session_state.chat, CUR)
        st.chat_message("assistant").write(ans)
        st.session_state.chat += [{"role": "user", "content": p}, {"role": "assistant", "content": ans}]


{"Home": page_home, "Add & Import": page_add, "Transactions": page_transactions, "Budgets": page_budgets,
 "Insights": page_insights, "Goals": page_goals, "Pay": page_pay, "Bank Accounts": page_banks, "Assistant": page_assistant}[current]()
