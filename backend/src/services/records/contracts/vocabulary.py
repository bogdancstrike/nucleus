"""A contract's vocabulary: stages and their labels, billing terms, currencies, risk bands and permissions."""

from __future__ import annotations


VIEW = "records.view"


MANAGE = "contracts.manage"


STAGES = ("UPCOMING", "NEGOTIATION", "COMMITTED", "RENEWED", "CHURNED")


STAGE_LABELS = {
    "UPCOMING": "Upcoming", "NEGOTIATION": "In negotiation", "COMMITTED": "Committed",
    "RENEWED": "Renewed", "CHURNED": "Churned",
}


OPEN_STAGES = ("UPCOMING", "NEGOTIATION", "COMMITTED")


CLOSED_STAGES = ("RENEWED", "CHURNED")


DEFAULT_PROBABILITY = {"UPCOMING": 50, "NEGOTIATION": 65, "COMMITTED": 90, "RENEWED": 100, "CHURNED": 0}


BILLING = ("MONTHLY", "QUARTERLY", "ANNUAL")


CURRENCIES = ("EUR", "USD", "GBP")


AT_RISK_BANDS = ("AT_RISK", "CRITICAL")
