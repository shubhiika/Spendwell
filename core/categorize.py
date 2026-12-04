"""Keyword-based transaction categorisation (swap for an ML model later)."""
import re

EXPENSE_RULES = {
    "Food & Dining": ["swiggy", "zomato", "restaurant", "cafe", "dominos", "mcdonald", "kfc", "starbucks", "canteen", "food"],
    "Groceries": ["bigbasket", "blinkit", "zepto", "grocery", "dmart", "supermarket", "vegetable", "kirana"],
    "Transport": ["uber", "ola", "rapido", "metro", "irctc", "petrol", "fuel", "bus", "railway", "fastag"],
    "Shopping": ["amazon", "flipkart", "myntra", "ajio", "meesho", "mall", "shopping"],
    "Bills & Utilities": ["electricity", "recharge", "jio", "airtel", "vodafone", "broadband", "wifi", "gas", "water bill", "bill"],
    "Entertainment": ["netflix", "spotify", "hotstar", "prime video", "bookmyshow", "movie", "youtube", "game"],
    "Education": ["tuition", "course", "udemy", "coursera", "books", "college", "fees", "exam"],
    "Health": ["pharmacy", "medical", "apollo", "hospital", "doctor", "gym", "clinic"],
    "Rent": ["rent", "hostel", "pg "],
}
INCOME_RULES = {
    "Salary": ["salary", "payroll", "stipend"],
    "Freelance": ["freelance", "client", "project payment"],
    "Allowance": ["allowance", "pocket money", "parents"],
    "Interest": ["interest", "dividend"],
}
EXPENSE_CATEGORIES = list(EXPENSE_RULES) + ["Other"]
INCOME_CATEGORIES = list(INCOME_RULES) + ["Other Income"]


def categorize(description: str, txn_type: str) -> str:
    text = (description or "").lower()
    rules, default = (INCOME_RULES, "Other Income") if txn_type == "income" else (EXPENSE_RULES, "Other")
    for category, words in rules.items():
        if any(re.search(r"\b" + re.escape(w.strip()), text) for w in words):
            return category
    return default
