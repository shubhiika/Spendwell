"""SQLite storage. Every row carries user_id so a Supabase/Postgres swap is a drop-in."""
import hashlib
import os
import sqlite3
from contextlib import contextmanager

import pandas as pd

DB_PATH = os.getenv("SPENDWELL_DB", os.path.join(os.path.dirname(__file__), "..", "data", "spendwell.db"))


@contextmanager
def conn():
    c = sqlite3.connect(DB_PATH)
    try:
        yield c
        c.commit()
    finally:
        c.close()


def init_db():
    os.makedirs(os.path.dirname(os.path.abspath(DB_PATH)), exist_ok=True)
    with conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS transactions(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL DEFAULT 'local',
            date TEXT NOT NULL, description TEXT NOT NULL,
            amount REAL NOT NULL CHECK(amount > 0),
            type TEXT NOT NULL CHECK(type IN ('income','expense')),
            category TEXT NOT NULL, source TEXT NOT NULL DEFAULT 'manual',
            hash TEXT NOT NULL, UNIQUE(user_id, hash))""")
        c.execute("""CREATE TABLE IF NOT EXISTS budgets(
            user_id TEXT NOT NULL DEFAULT 'local', category TEXT NOT NULL,
            monthly_limit REAL NOT NULL, PRIMARY KEY(user_id, category))""")
        c.execute("CREATE TABLE IF NOT EXISTS settings(user_id TEXT NOT NULL, key TEXT NOT NULL, value TEXT, PRIMARY KEY(user_id,key))")
        c.execute("""CREATE TABLE IF NOT EXISTS goals(
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL, name TEXT NOT NULL,
            target REAL NOT NULL, saved REAL NOT NULL DEFAULT 0, deadline TEXT)""")
        c.execute("""CREATE TABLE IF NOT EXISTS bank_links(
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL, provider TEXT NOT NULL,
            bank_name TEXT NOT NULL, consent_enc TEXT NOT NULL, status TEXT NOT NULL,
            last_sync TEXT, created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")


# ---------- transactions ----------
def _hash(date, description, amount, typ):
    return hashlib.sha1(f"{date}|{description.strip().lower()}|{amount:.2f}|{typ}".encode()).hexdigest()


def add_transactions(rows, user_id="local"):
    """rows: iterable of dicts. Returns (inserted, skipped_duplicates)."""
    inserted = skipped = 0
    with conn() as c:
        for r in rows:
            date = pd.to_datetime(r["date"]).strftime("%Y-%m-%d")
            amount = round(float(r["amount"]), 2)
            cur = c.execute(
                "INSERT OR IGNORE INTO transactions(user_id,date,description,amount,type,category,source,hash)"
                " VALUES(?,?,?,?,?,?,?,?)",
                (user_id, date, r["description"].strip(), amount, r["type"], r["category"],
                 r.get("source", "manual"), _hash(date, r["description"], amount, r["type"])))
            inserted += cur.rowcount
            skipped += 0 if cur.rowcount else 1
    return inserted, skipped


def get_transactions(user_id="local") -> pd.DataFrame:
    with conn() as c:
        df = pd.read_sql_query(
            "SELECT id,date,description,amount,type,category,source FROM transactions WHERE user_id=? ORDER BY date DESC, id DESC",
            c, params=(user_id,))
    df["date"] = pd.to_datetime(df["date"])
    return df


def delete_transactions(ids, user_id="local"):
    with conn() as c:
        c.executemany("DELETE FROM transactions WHERE id=? AND user_id=?", [(int(i), user_id) for i in ids])


def delete_by_source(source, user_id="local"):
    with conn() as c:
        c.execute("DELETE FROM transactions WHERE user_id=? AND source=?", (user_id, source))


def clear_transactions(user_id="local"):
    with conn() as c:
        c.execute("DELETE FROM transactions WHERE user_id=?", (user_id,))


# ---------- budgets ----------
def set_budget(category, limit, user_id="local"):
    with conn() as c:
        if limit and limit > 0:
            c.execute("INSERT OR REPLACE INTO budgets VALUES(?,?,?)", (user_id, category, float(limit)))
        else:
            c.execute("DELETE FROM budgets WHERE user_id=? AND category=?", (user_id, category))


def get_budgets(user_id="local") -> dict:
    with conn() as c:
        return dict(c.execute("SELECT category, monthly_limit FROM budgets WHERE user_id=?", (user_id,)).fetchall())


# ---------- settings ----------
def get_setting(key, user_id="local"):
    with conn() as c:
        row = c.execute("SELECT value FROM settings WHERE user_id=? AND key=?", (user_id, key)).fetchone()
    return row[0] if row else None


def set_setting(key, value, user_id="local"):
    with conn() as c:
        c.execute("INSERT OR REPLACE INTO settings VALUES(?,?,?)", (user_id, key, value))


# ---------- goals ----------
def add_goal(name, target, deadline=None, user_id="local"):
    with conn() as c:
        c.execute("INSERT INTO goals(user_id,name,target,deadline) VALUES(?,?,?,?)",
                  (user_id, name.strip(), float(target), str(deadline) if deadline else None))


def get_goals(user_id="local") -> pd.DataFrame:
    with conn() as c:
        return pd.read_sql_query("SELECT id,name,target,saved,deadline FROM goals WHERE user_id=? ORDER BY id", c, params=(user_id,))


def contribute_goal(goal_id, amount, user_id="local"):
    with conn() as c:
        c.execute("UPDATE goals SET saved = MAX(0, saved + ?) WHERE id=? AND user_id=?", (float(amount), int(goal_id), user_id))


def delete_goal(goal_id, user_id="local"):
    with conn() as c:
        c.execute("DELETE FROM goals WHERE id=? AND user_id=?", (int(goal_id), user_id))


# ---------- bank links ----------
def add_link(provider, bank_name, consent_enc, status="PENDING", user_id="local"):
    with conn() as c:
        return c.execute("INSERT INTO bank_links(user_id,provider,bank_name,consent_enc,status) VALUES(?,?,?,?,?)",
                         (user_id, provider, bank_name, consent_enc, status)).lastrowid


def get_links(user_id="local") -> pd.DataFrame:
    with conn() as c:
        return pd.read_sql_query("SELECT id,provider,bank_name,consent_enc,status,last_sync FROM bank_links WHERE user_id=? ORDER BY id",
                                 c, params=(user_id,))


def update_link(link_id, user_id="local", **fields):
    allowed = {"status", "last_sync"}
    sets = {k: v for k, v in fields.items() if k in allowed}
    if not sets:
        return
    with conn() as c:
        c.execute(f"UPDATE bank_links SET {', '.join(k + '=?' for k in sets)} WHERE id=? AND user_id=?",
                  (*sets.values(), int(link_id), user_id))


def delete_link(link_id, user_id="local"):
    with conn() as c:
        c.execute("DELETE FROM bank_links WHERE id=? AND user_id=?", (int(link_id), user_id))
