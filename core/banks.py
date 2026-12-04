"""Consent-based bank connectivity.

India's Account Aggregator (AA) framework only lets RBI/SEBI/IRDAI/PFRDA-regulated entities (FIUs)
request live bank data, always with the customer's explicit, revocable consent. A student project
therefore uses SandboxProvider (fictional bank). AAProvider is the slot where a licensed FIU partner's
API would plug in. SpendWell never asks for or stores bank login credentials.
"""
import secrets
from abc import ABC, abstractmethod

from . import sample


class NotConfigured(Exception):
    pass


class BankProvider(ABC):
    id: str
    label: str
    banks: list[str]

    @abstractmethod
    def create_consent(self, bank: str) -> str: ...

    @abstractmethod
    def fetch(self, consent_ref: str) -> list[dict]: ...


class SandboxProvider(BankProvider):
    id = "sandbox"
    label = "Sandbox (fictional data)"
    banks = ["Demo Bank of India", "Sample Co-operative Bank"]

    def create_consent(self, bank):
        return "sbx_" + secrets.token_hex(8)

    def fetch(self, consent_ref):
        seed = int(consent_ref[4:12], 16)
        rows = sample.generate(months=3, seed=seed)
        for r in rows:
            r["source"] = "bank:sandbox"
        return rows


class AAProvider(BankProvider):
    id = "aa"
    label = "Account Aggregator (needs licensed FIU partner)"
    banks = []

    def create_consent(self, bank):
        raise NotConfigured("Live Account Aggregator access needs a regulated FIU partner and their API credentials.")

    def fetch(self, consent_ref):
        raise NotConfigured("Not configured.")


PROVIDERS = {p.id: p() for p in (SandboxProvider, AAProvider)}


def get_provider(pid: str) -> BankProvider:
    return PROVIDERS[pid]
