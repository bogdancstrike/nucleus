"""Sample platform traffic: user agents, API paths, alert rules and email templates."""

from __future__ import annotations


USER_AGENTS: tuple[str, ...] = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_6) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64; rv:130.0) Gecko/20100101 Firefox/130.0",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148",
    "Mozilla/5.0 (Linux; Android 15; Pixel 9) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0 Safari/537.36 Edg/139.0",
)


API_PATHS: tuple[str, ...] = (
    "/platform/entities/project/records",
    "/platform/entities/customer/records",
    "/platform/entities/order/records",
    "/platform/entities/ticket/records",
    "/platform/dashboard/kpis",
    "/platform/search/advanced",
    "/platform/admin/users",
    "/platform/reports/run",
    "/platform/files",
    "/platform/tasks",
)


#: (name, resource type, severity)
ALERT_RULES: tuple[tuple[str, str, str], ...] = (
    ("Overdue critical tasks", "task", "CRITICAL"),
    ("SLA breach imminent", "ticket", "WARNING"),
    ("Orders stuck in fulfilment", "order", "WARNING"),
    ("Devices offline over 24h", "device", "WARNING"),
    ("Projects trending off track", "project", "WARNING"),
    ("Customers with no contact in 90 days", "customer", "INFO"),
    ("Failed jobs in the last hour", "job", "CRITICAL"),
    ("Unusual sign-in volume", "user", "CRITICAL"),
    ("Storage quota above 85%", "file", "WARNING"),
    ("Invoices overdue beyond 30 days", "order", "CRITICAL"),
)


#: (code, name, category, subject)
EMAIL_TEMPLATES: tuple[tuple[str, str, str, str], ...] = (
    ("welcome", "Welcome email", "TRANSACTIONAL", "Welcome to {{app_name}}"),
    ("password-reset", "Password reset", "TRANSACTIONAL", "Reset your {{app_name}} password"),
    ("task-assigned", "Task assigned", "NOTIFICATION", "{{actor}} assigned you {{task}}"),
    ("mention", "Mention", "NOTIFICATION", "{{actor}} mentioned you in {{resource}}"),
    ("digest", "Daily digest", "NOTIFICATION", "Your {{app_name}} digest for {{date}}"),
    ("export-ready", "Export ready", "NOTIFICATION", "Your export of {{entity}} is ready"),
    ("invite", "User invitation", "TRANSACTIONAL", "{{actor}} invited you to {{app_name}}"),
    ("sla-breach", "SLA breach", "ALERT", "SLA breached on {{reference}}"),
    ("invoice-due", "Invoice due", "COMMERCIAL", "Invoice {{reference}} is due on {{date}}"),
    ("renewal", "Renewal reminder", "COMMERCIAL", "{{customer}} renews on {{date}}"),
    ("incident", "Incident notice", "ALERT", "Incident: {{title}}"),
    ("report-ready", "Scheduled report", "NOTIFICATION", "{{report}} for {{period}}"),
)
