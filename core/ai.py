"""AI assistant. Only aggregated summaries are sent to the model, never the raw ledger.
Works without an API key via an offline fallback so the demo never breaks."""
import os

from . import analytics as an

MODEL = os.getenv("SPENDWELL_MODEL", "claude-sonnet-5-5")
SYSTEM = ("You are SpendWell, a careful personal-finance assistant. Answer ONLY from the data summary provided. "
          "If the data does not contain the answer, say so. Give short, practical, non-judgmental suggestions. "
          "You are not a licensed financial advisor; do not recommend specific securities.")


def build_context(df, budgets, month, cur="₹") -> str:
    d = an.filter_month(df, month)
    s = an.summary(d)
    lines = [f"Period: {month or 'all time'}",
             f"Income {cur}{s['income']:,.0f}; Expenses {cur}{s['expenses']:,.0f}; Balance {cur}{s['balance']:,.0f}; "
             f"Savings rate {s['savings_rate']:.0f}%", "Spending by category:"]
    lines += [f"- {r.category}: {cur}{r.amount:,.0f}" for r in an.by_category(d).itertuples()]
    bs = an.budget_status(d, budgets)
    if not bs.empty:
        lines.append("Budgets:")
        lines += [f"- {r.category}: {cur}{r.spent:,.0f} of {cur}{r.limit:,.0f} ({r.used_pct:.0f}%, {r.status})" for r in bs.itertuples()]
    f = an.forecast(df, month)
    score, _ = an.health_score(df, budgets, month)
    lines.append(f"Projected month-end spending {cur}{f['projected']:,.0f}; financial health score {score}/100")
    m = an.monthly(df)
    if not m.empty:
        lines.append("Monthly totals:")
        lines += [f"- {r.month}: income {cur}{r.income:,.0f}, expense {cur}{r.expense:,.0f}" for r in m.itertuples()]
    rec = an.recurring(df)
    if not rec.empty:
        lines.append("Recurring: " + "; ".join(f"{r.description} ~{cur}{r.avg_amount:,.0f}" for r in rec.itertuples()))
    return "\n".join(lines)


def ai_available() -> bool:
    return bool(os.getenv("ANTHROPIC_API_KEY"))


def ask(question: str, df, budgets, month, history=None, cur="₹") -> str:
    context = build_context(df, budgets, month, cur)
    if not ai_available():
        tips = an.insights(df, budgets, month, cur)
        return ("_AI key not configured — showing rule-based insights instead._\n\n"
                + "\n".join(f"- {t}" for t in tips or ["Add some transactions first."]))
    try:
        import anthropic
        client = anthropic.Anthropic()
        msgs = [{"role": m["role"], "content": m["content"]} for m in (history or [])][-6:]
        msgs.append({"role": "user", "content": f"Data summary:\n{context}\n\nQuestion: {question}"})
        resp = client.messages.create(model=MODEL, max_tokens=700, system=SYSTEM, messages=msgs)
        return resp.content[0].text
    except Exception as e:  # network / quota / bad key: degrade gracefully
        tips = an.insights(df, budgets, month, cur)
        return f"_AI unavailable ({type(e).__name__}). Rule-based insights:_\n\n" + "\n".join(f"- {t}" for t in tips)
