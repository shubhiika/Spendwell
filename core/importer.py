"""Flexible bank-statement CSV parser (handles debit/credit or signed-amount layouts)."""
import pandas as pd

from .categorize import categorize

DATE_COLS = ["date", "txn date", "transaction date", "value date", "posting date"]
DESC_COLS = ["description", "narration", "details", "particulars", "remarks", "transaction details"]
AMOUNT_COLS = ["amount", "transaction amount"]
DEBIT_COLS = ["debit", "withdrawal", "withdrawal amt.", "withdrawals", "dr"]
CREDIT_COLS = ["credit", "deposit", "deposit amt.", "deposits", "cr"]
TYPE_COLS = ["type", "transaction type", "dr/cr"]


def _find(cols, candidates):
    for cand in candidates:
        if cand in cols:
            return cols[cand]
    return None


def _num(series):
    return pd.to_numeric(series.astype(str).str.replace(r"[₹,\s]", "", regex=True).replace({"": None, "nan": None}),
                         errors="coerce")


def parse_statement(file) -> pd.DataFrame:
    raw = pd.read_csv(file)
    cols = {c.strip().lower(): c for c in raw.columns}
    d, desc = _find(cols, DATE_COLS), _find(cols, DESC_COLS)
    if not d or not desc:
        raise ValueError(f"CSV needs a date and description column. Found: {list(raw.columns)}")
    out = pd.DataFrame({"date": pd.to_datetime(raw[d], dayfirst=True, errors="coerce"),
                        "description": raw[desc].astype(str).str.strip()})
    amt, deb, cred, typ = (_find(cols, x) for x in (AMOUNT_COLS, DEBIT_COLS, CREDIT_COLS, TYPE_COLS))
    if deb and cred:
        debit, credit = _num(raw[deb]).fillna(0), _num(raw[cred]).fillna(0)
        out["amount"] = (credit - debit).abs()
        out["type"] = ["income" if cr > 0 else "expense" for cr in credit]
    elif amt:
        value = _num(raw[amt])
        if typ:
            out["type"] = raw[typ].astype(str).str.lower().map(
                lambda t: "income" if t.startswith(("cr", "inc")) else "expense")
            out["amount"] = value.abs()
        else:  # negative = expense
            out["type"] = ["income" if v > 0 else "expense" for v in value.fillna(0)]
            out["amount"] = value.abs()
    else:
        raise ValueError("CSV needs an Amount column, or Debit and Credit columns.")
    bad = out["date"].isna() | out["amount"].isna() | (out["amount"] <= 0) | (out["description"] == "")
    out = out[~bad].copy()
    out["category"] = [categorize(t, k) for t, k in zip(out["description"], out["type"])]
    out["source"] = "import"
    out.attrs["skipped_invalid"] = int(bad.sum())
    return out.reset_index(drop=True)
