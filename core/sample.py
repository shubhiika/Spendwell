"""Fictional demo data - clearly NOT real bank data."""
import random
from datetime import date, timedelta

from .categorize import categorize


def generate(months: int = 3, seed: int = 7):
    rnd = random.Random(seed)
    today = date.today()
    rows = []
    first = (today.replace(day=1) - timedelta(days=30 * (months - 1))).replace(day=1)
    d = first
    for m in range(months):
        y, mo = d.year, d.month
        rows += [(date(y, mo, 1), "Stipend credit", 25000, "income"),
                 (date(y, mo, 2), "Hostel rent", 6500, "expense"),
                 (date(y, mo, 5), "Netflix subscription", 199, "expense"),
                 (date(y, mo, 6), "Jio recharge", 299, "expense")]
        if rnd.random() > 0.4:
            rows.append((date(y, mo, 15), "Freelance client payment", rnd.choice([3000, 4500, 6000]), "income"))
        for _ in range(rnd.randint(14, 20)):
            desc, lo, hi = rnd.choice([("Swiggy order", 150, 450), ("Zomato order", 180, 500), ("Uber ride", 80, 350),
                ("Metro card top-up", 100, 300), ("BigBasket groceries", 300, 1200), ("Amazon purchase", 250, 2500),
                ("Campus canteen", 40, 150), ("Pharmacy", 80, 600), ("BookMyShow movie", 200, 600),
                ("Udemy course", 399, 699), ("Random cash spend", 50, 400)])
            day = rnd.randint(1, 28)
            rows.append((date(y, mo, day), desc, rnd.randint(lo, hi), "expense"))
        d = (d.replace(day=28) + timedelta(days=5)).replace(day=1)
    return [{"date": r[0], "description": r[1], "amount": r[2], "type": r[3],
             "category": categorize(r[1], r[3]), "source": "sample"} for r in rows if r[0] <= today]
