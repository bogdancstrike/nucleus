"""Words the seed builds orders, products and devices from."""

from __future__ import annotations

from src.core import vocabulary
from src.core.vocabulary import weighted


ORDER_STATUSES = weighted(
    vocabulary.ORDER_STATUS, (0.12, 0.2, 0.15, 0.16, 0.29, 0.05, 0.03)
)


PAYMENT_STATUSES = weighted(vocabulary.PAYMENT_STATUS, (0.62, 0.2, 0.08, 0.05, 0.05))


ORDER_CHANNELS = vocabulary.ORDER_CHANNEL


#: Three-to-one in favour of the home currency, so totals are not uniformly mixed.
ORDER_CURRENCIES: tuple[str, ...] = ("EUR", "EUR", "EUR", "USD", "GBP")


#: (name, unit price, unit)
PRODUCTS: tuple[tuple[str, float, str], ...] = (
    ("Platform licence — Standard", 1200.0, "seat/year"),
    ("Platform licence — Enterprise", 3400.0, "seat/year"),
    ("Implementation services", 950.0, "day"),
    ("Priority support", 480.0, "month"),
    ("Data migration package", 6500.0, "project"),
    ("Additional storage — 1 TB", 220.0, "month"),
    ("Training workshop", 1750.0, "session"),
    ("Custom integration", 4200.0, "project"),
    ("Sandbox environment", 310.0, "month"),
    ("Extended audit retention", 640.0, "year"),
    ("Gateway appliance", 2890.0, "unit"),
    ("Edge sensor kit", 415.0, "unit"),
)


DEVICE_MANUFACTURERS: tuple[str, ...] = (
    "Aeris", "Bolder", "Cygnus", "Dynamo", "Elpis", "Fluxtron", "Halberd",
)


DEVICE_KINDS = weighted(vocabulary.DEVICE_KIND, (0.38, 0.18, 0.14, 0.12, 0.12, 0.06))


DEVICE_STATUSES = weighted(vocabulary.DEVICE_STATUS, (0.66, 0.14, 0.09, 0.07, 0.04))
