"""Seeded integrations and the services the health page monitors."""

from __future__ import annotations

from src.core import vocabulary


#: (key, name, provider, category, icon). The categories are asserted against
#: the vocabulary below rather than trusted — one spelled only here is one the
#: page's filter cannot offer.
INTEGRATIONS: tuple[tuple[str, str, str, str, str], ...] = (
    ("slack", "Slack", "Slack", "MESSAGING", "message"),
    ("teams", "Microsoft Teams", "Microsoft", "MESSAGING", "message"),
    ("jira", "Jira", "Atlassian", "ISSUE_TRACKING", "bug"),
    ("github", "GitHub", "GitHub", "SOURCE_CONTROL", "code"),
    ("salesforce", "Salesforce", "Salesforce", "CRM", "briefcase"),
    ("hubspot", "HubSpot", "HubSpot", "CRM", "briefcase"),
    ("stripe", "Stripe", "Stripe", "PAYMENTS", "credit-card"),
    ("sendgrid", "SendGrid", "Twilio", "EMAIL", "mail"),
    ("s3", "Amazon S3", "AWS", "STORAGE", "database"),
    ("snowflake", "Snowflake", "Snowflake", "ANALYTICS", "bar-chart"),
    ("pagerduty", "PagerDuty", "PagerDuty", "ALERTING", "bell"),
    ("okta", "Okta", "Okta", "IDENTITY", "shield"),
)


#: (key, name, category)
MONITORED_SERVICES: tuple[tuple[str, str, str], ...] = (
    ("database", "PostgreSQL", "DATASTORE"),
    ("cache", "Redis", "DATASTORE"),
    ("identity", "Keycloak", "IDENTITY"),
    ("storage", "Object storage", "STORAGE"),
    ("mail", "Mail relay", "EMAIL"),
    ("search", "Search index", "SERVICE"),
    ("jobs", "Job runner", "SERVICE"),
    ("api", "Public API", "SERVICE"),
)


assert {category for _, _, _, category, _ in INTEGRATIONS} <= set(
    vocabulary.INTEGRATION_CATEGORY
), "a seeded integration has a category the vocabulary does not declare"
