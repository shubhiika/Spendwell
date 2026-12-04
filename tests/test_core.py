import io
import os
import tempfile

import pandas as pd
import pytest

os.environ["SPENDWELL_DB"] = os.path.join(tempfile.mkdtemp(), "t.db")
from core import analytics as an, db, ai
from core.categorize import categorize
from core.importer import parse_statement
from core.sample import generate


def test_categorize():
    assert categorize("Swiggy order", "expense") == "Food & Dining"
    assert categorize("Monthly salary", "income") == "Salary"
    assert categorize("xyz", "expense") == "Other"


def test_import_debit_credit_and_dedupe():
    csv = "Date,Narration,Withdrawal Amt.,Deposit Amt.\n01/10/2026,UBER TRIP,250.00,\n02/10/2026,SALARY,,30000\nbad,x,1,\n"
    df = parse_statement(io.StringIO(csv))
    assert len(df) == 2 and df.attrs["skipped_invalid"] == 1
    assert df.loc[0, "date"].month == 10 and df.loc[0, "type"] == "expense"
    db.init_db()
    assert db.add_transactions(df.to_dict("records")) == (2, 0)
    assert db.add_transactions(df.to_dict("records")) == (0, 2)


def test_import_signed_amount():
    df = parse_statement(io.StringIO("Date,Description,Amount\n2026-10-01,Netflix,-199\n2026-10-02,Stipend,5000\n"))
    assert list(df["type"]) == ["expense", "income"]


def test_analytics_and_budget():
    db.clear_transactions()
    db.add_transactions(generate())
    df = db.get_transactions()
    s = an.summary(df)
    assert s["income"] > 0 and s["balance"] == pytest.approx(s["income"] - s["expenses"])
    month = df["date"].max().strftime("%Y-%m")
    bs = an.budget_status(an.filter_month(df, month), {"Rent": 5000})
    assert bs.loc[0, "status"] == "over"
    assert not an.recurring(df).empty
    assert an.insights(df, {"Rent": 5000}, month)


def test_ai_fallback_without_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    df = db.get_transactions()
    out = ai.ask("where do I overspend?", df, {}, None)
    assert "rule-based" in out
    assert "Income" in ai.build_context(df, {}, None)


def test_empty_df_safe():
    e = db.get_transactions("nobody")
    assert an.summary(e)["income"] == 0 and an.monthly(e).empty and an.by_category(e).empty


def test_new_features():
    import pandas as pd
    from core import banks, payments, security
    db.clear_transactions()
    db.add_transactions(generate())
    df = db.get_transactions()
    month = df["date"].max().strftime("%Y-%m")
    f = an.forecast(df, month)
    assert f["projected"] >= f["spent"] > 0
    score, notes = an.health_score(df, {"Rent": 9000}, month)
    assert 0 <= score <= 100 and len(notes) == 4
    assert an.safe_to_spend(df, {}, month) is None
    an.anomalies(df); an.upcoming_bills(df)
    # security
    assert security.decrypt(security.encrypt("tok")) == "tok"
    h = security.hash_pin("secret1")
    assert security.verify_pin("secret1", h) and not security.verify_pin("nope", h)
    # bank sandbox + goals + settings
    p = banks.get_provider("sandbox")
    ref = p.create_consent("Demo Bank of India")
    assert p.fetch(ref) == p.fetch(ref)
    with pytest.raises(banks.NotConfigured):
        banks.get_provider("aa").create_consent("x")
    db.add_goal("Laptop", 50000)
    g = db.get_goals()
    db.contribute_goal(int(g.iloc[0]["id"]), 5000)
    assert db.get_goals().iloc[0]["saved"] == 5000
    db.set_setting("k", "v"); assert db.get_setting("k") == "v"
    lid = db.add_link("sandbox", "Demo", security.encrypt(ref)); db.update_link(lid, status="ACTIVE")
    assert db.get_links().iloc[0]["status"] == "ACTIVE"


def test_upi_link():
    from core import payments
    link = payments.upi_link("asha@okbank", "Asha K", 250, "lunch")
    assert link.startswith("upi://pay?pa=asha%40okbank") and "am=250.00" in link
    for bad in [("bad vpa", "A", 10), ("a@b", "A", 10), ("asha@okbank", "A", 0), ("asha@okbank", "A", 10**7)]:
        with pytest.raises(ValueError):
            payments.upi_link(bad[0], bad[1], bad[2])


def test_theme_css():
    from core import theme
    css = theme.css()
    assert "Cormorant+Garamond" in css and "--rose:#E3A68F" in css
    assert len(set(theme.COLORWAY)) == len(theme.COLORWAY)


def test_insight_helpers():
    db.clear_transactions()
    db.add_transactions(generate())
    df = db.get_transactions()
    month = df["date"].max().strftime("%Y-%m")
    fc = an.forecast(df, month)
    # health parts come back as four (label, points, maximum) rows that add up to the score
    score, notes = an.health_score(df, {"Rent": 9000}, month)
    parts = an.health_parts(notes)
    assert [p[2] for p in parts] == [40, 30, 15, 15]
    assert abs(sum(p[1] for p in parts) - score) <= 2          # each part is rounded on its own
    # running total never goes down and ends at the month's spending
    cum = an.cumulative_spend(df, month)
    assert cum["total"].is_monotonic_increasing
    assert cum["total"].iloc[-1] == pytest.approx(fc["spent"])
    # forecast against budgets
    assert an.forecast_vs_budget(fc, {}) is None
    v = an.forecast_vs_budget(fc, {"Rent": 1.0})
    assert v["over"] is True and v["diff"] > 0
    # recurring bills carry a due date and a "soon" flag
    bills = an.bills_with_due(df, today=pd.Timestamp("2000-01-01"))
    assert list(bills.columns) == ["description", "avg_amount", "months", "last_date", "due", "soon"]
    assert not bills["soon"].any()
    if not bills.empty:
        day_before = bills["due"].iloc[0] - pd.Timedelta(days=2)
        assert an.bills_with_due(df, today=day_before)["soon"].any()


def test_nav_pages_are_consistent():
    """Every page in the bar must have a screen, and the More dropdown must not repeat a visible page."""
    import re
    src = open(os.path.join(os.path.dirname(__file__), "..", "app.py"), encoding="utf-8").read()
    primary = re.search(r"PRIMARY = \[(.*?)\]", src).group(1)
    more = re.search(r"MORE = \[(.*?)\]", src).group(1)
    names = re.findall(r'"([^"]+)"', primary + "," + more)
    assert len(names) == len(set(names)) == 9
    for n in names:
        assert f'"{n}": page_' in src


def test_theme_has_navbar_and_logout():
    from core import theme
    css = theme.css()
    for hook in (".st-key-topbar", ".st-key-logout", ".st-key-more_wrap", ".st-key-menu_wrap", "@media (max-width: 1060px)"):
        assert hook in css


def test_spend_change_and_theme_pills():
    from core import theme
    df = pd.DataFrame({"date": pd.to_datetime(["2026-10-05", "2026-11-05"]), "description": ["a", "b"],
                       "amount": [100.0, 150.0], "type": ["expense", "expense"], "category": ["Other", "Other"]})
    assert an.spend_change(df, "2026-11") == pytest.approx(50.0)
    assert an.spend_change(df, "2026-10") is None          # no earlier month to compare with
    css = theme.css()
    assert "border-radius: 999px" in css and ".sw-panel" in css and ".sw-eyebrow.pg" in css
