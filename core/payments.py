"""UPI payment links. SpendWell never touches money: it builds a standard upi:// deep link that opens
the user's own UPI app (GPay, PhonePe, Paytm...) where they authenticate with their UPI PIN."""
import re
from urllib.parse import quote

VPA_RE = re.compile(r"^[a-zA-Z0-9.\-_]{2,256}@[a-zA-Z]{2,64}$")
MAX_AMOUNT = 100000.0


def upi_link(vpa: str, payee: str, amount: float, note: str = "") -> str:
    vpa = vpa.strip()
    if not VPA_RE.match(vpa):
        raise ValueError("Enter a valid UPI ID like name@bank.")
    if not payee.strip():
        raise ValueError("Enter the payee name.")
    if not (0 < amount <= MAX_AMOUNT):
        raise ValueError(f"Amount must be between 1 and {MAX_AMOUNT:,.0f}.")
    q = f"pa={quote(vpa)}&pn={quote(payee.strip())}&am={amount:.2f}&cu=INR"
    if note.strip():
        q += f"&tn={quote(note.strip()[:50])}"
    return "upi://pay?" + q


def qr_svg(link: str) -> str | None:
    """Inline SVG QR if the optional `segno` package is installed."""
    try:
        import segno
        return segno.make(link, error="m").svg_inline(scale=5, dark="#1B2559", border=2)
    except Exception:
        return None
