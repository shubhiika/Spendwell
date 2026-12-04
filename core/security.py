"""PIN hashing (scrypt) and field encryption (Fernet). No bank passwords are ever stored."""
import base64
import hashlib
import hmac
import os

from cryptography.fernet import Fernet

KEY_PATH = os.path.join(os.path.dirname(__file__), "..", "data", ".secret.key")


def _fernet() -> Fernet:
    env = os.getenv("SPENDWELL_SECRET")
    if env:
        return Fernet(base64.urlsafe_b64encode(hashlib.sha256(env.encode()).digest()))
    os.makedirs(os.path.dirname(os.path.abspath(KEY_PATH)), exist_ok=True)
    if not os.path.exists(KEY_PATH):
        with open(KEY_PATH, "wb") as f:
            f.write(Fernet.generate_key())
        try:
            os.chmod(KEY_PATH, 0o600)
        except OSError:
            pass
    with open(KEY_PATH, "rb") as f:
        return Fernet(f.read())


def encrypt(text: str) -> str:
    return _fernet().encrypt(text.encode()).decode()


def decrypt(token: str) -> str:
    return _fernet().decrypt(token.encode()).decode()


def hash_pin(pin: str) -> str:
    salt = os.urandom(16)
    h = hashlib.scrypt(pin.encode(), salt=salt, n=2 ** 14, r=8, p=1, dklen=32)
    return f"{salt.hex()}${h.hex()}"


def verify_pin(pin: str, stored: str) -> bool:
    try:
        salt_hex, h_hex = stored.split("$")
        h = hashlib.scrypt(pin.encode(), salt=bytes.fromhex(salt_hex), n=2 ** 14, r=8, p=1, dklen=32)
        return hmac.compare_digest(h.hex(), h_hex)
    except Exception:
        return False
