"""Words the seed writes mail from: paragraphs, labels, folders, priorities, outside domains."""

from __future__ import annotations

from src.core import vocabulary
from src.core.vocabulary import weighted


EMAIL_PARAGRAPHS: tuple[str, ...] = (
    "Thanks for pulling this together. I have gone through the numbers and they "
    "line up with what finance sent over on Tuesday, with one exception noted below.",
    "Could you confirm whether this needs sign-off from the steering group before "
    "we proceed? I would rather ask now than unpick it afterwards.",
    "The window is confirmed. We will start at 22:00 and expect to be finished "
    "before 02:00; the service stays available throughout, read-only for the last hour.",
    "I have attached the revised version. The only substantive change is in section "
    "four, where the retention period moves from twelve to twenty-four months.",
    "This is now blocked on the vendor. I have chased twice and will escalate on "
    "Friday if there is still no response.",
    "Short version: it works, but it is slower than we would like above about two "
    "hundred concurrent users. Detail and numbers below.",
    "Happy to walk through this on a call if that is easier — I have time Thursday "
    "morning or any time Friday.",
    "Noting for the record that we agreed to defer the second phase until the "
    "budget for next year is confirmed.",
    "Please treat the figures as provisional until the reconciliation finishes "
    "tonight. I will send a corrected version if anything moves.",
    "The customer is understandably frustrated. I have offered a credit for the "
    "affected period and a call with the account team next week.",
)


EMAIL_LABELS: tuple[str, ...] = (
    "Finance", "Legal", "Customers", "Urgent", "Follow-up", "Internal",
    "Vendors", "Projects", "Reports", "Escalation",
)


EMAIL_FOLDERS = weighted(vocabulary.EMAIL_SEEDED_FOLDER, (0.58, 0.22, 0.12, 0.05, 0.03))


EMAIL_PRIORITIES = weighted(vocabulary.EMAIL_PRIORITY, (0.05, 0.82, 0.13))


EXTERNAL_DOMAINS: tuple[str, ...] = (
    "northwind-group.com", "contoso-systems.eu", "lakeside-logistics.nl",
    "ironwood-partners.co.uk", "brightpath-labs.io", "meridian-energy.de",
)
