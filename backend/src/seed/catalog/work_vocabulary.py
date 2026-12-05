"""Words the seed builds projects and tasks from: names, statuses, phases, priorities."""

from __future__ import annotations

from src.core import vocabulary
from src.core.vocabulary import weighted


PROJECT_ADJECTIVES: tuple[str, ...] = (
    "Unified", "Next-Generation", "Automated", "Consolidated", "Federated",
    "Realtime", "Self-Service", "Regional", "Modular", "Zero-Touch",
    "Predictive", "Streamlined", "Integrated", "Resilient", "Cross-Border",
)


PROJECT_SUBJECTS: tuple[str, ...] = (
    "Billing Platform", "Customer Portal", "Warehouse Automation",
    "Data Lakehouse", "Identity Migration", "Field Service App",
    "Partner Onboarding", "Fraud Detection", "Supply Chain Visibility",
    "Payment Orchestration", "Document Archive", "Reporting Suite",
    "Contact Centre", "Asset Registry", "Compliance Programme",
    "Network Modernisation", "Employee Intranet", "Sales Enablement",
    "Inventory Forecasting", "Quality Management",
)


PROJECT_STATUSES = weighted(vocabulary.PROJECT_STATUS, (0.45, 0.15, 0.1, 0.22, 0.05, 0.03))


PROJECT_PHASES = vocabulary.PROJECT_PHASE


PROJECT_HEALTH = weighted(vocabulary.PROJECT_HEALTH, (0.62, 0.24, 0.14))


PRIORITIES = weighted(vocabulary.PRIORITY, (0.2, 0.45, 0.25, 0.1))


TASK_VERBS: tuple[str, ...] = (
    "Migrate", "Refactor", "Document", "Investigate", "Automate", "Review",
    "Roll out", "Harden", "Benchmark", "Decommission", "Instrument",
    "Consolidate", "Validate", "Escalate", "Reconcile", "Draft", "Audit",
)


TASK_OBJECTS: tuple[str, ...] = (
    "the invoicing service", "the onboarding flow", "the nightly export",
    "the permission matrix", "the search index", "the audit retention job",
    "the customer import", "the alerting rules", "the staging database",
    "the API rate limits", "the notification templates", "the backup schedule",
    "the SSO configuration", "the reporting pipeline", "the file storage tier",
    "the device firmware rollout", "the quarterly reconciliation",
    "the incident runbook", "the data retention policy", "the pricing table",
)


TASK_STATUSES = weighted(vocabulary.TASK_STATUS, (0.16, 0.14, 0.22, 0.07, 0.11, 0.26, 0.04))
