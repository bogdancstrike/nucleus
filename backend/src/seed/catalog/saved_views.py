"""Names for seeded reports, list views and saved searches."""

from __future__ import annotations


REPORT_NAMES: tuple[tuple[str, str, str], ...] = (
    ("Revenue by region", "order", "bar"),
    ("Ticket volume by category", "ticket", "line"),
    ("Project health overview", "project", "pie"),
    ("Task throughput by team", "task", "bar"),
    ("Customer lifetime value", "customer", "table"),
    ("Orders by channel", "order", "pie"),
    ("SLA compliance trend", "ticket", "line"),
    ("Device uptime by site", "device", "bar"),
    ("Storage growth", "file", "area"),
    ("Sign-in activity", "user", "line"),
)


#: Saved searches of the kind a *list's filter bar* saves: a name, its dataset,
#: and the one plain field filter it keeps (§46).
#:
#: Separate from `SAVED_SEARCH_NAMES` above, whose rows carry a condition tree
#: because they are the Data Explorer's. The distinction is load-bearing rather
#: than decorative: a tree cannot be shown as a row of facet selects, so a
#: dataset whose only saved searches came from the rule builder has a views
#: menu that can offer nothing but links back to the explorer. One of these per
#: dataset is what makes "open the list the way I saved it" demonstrable.
#:
#: Every field named here is one its page offers as a facet, and every value is
#: `core.vocabulary`'s own — so applying one shows the chip that produced it.
LIST_VIEWS: tuple[tuple[str, str, str, str], ...] = (
    ("High-priority tasks", "task", "priority", "HIGH"),
    ("Critical tickets", "ticket", "severity", "CRITICAL"),
    ("Churned customers", "customer", "lifecycle_stage", "CHURNED"),
    ("Off-track projects", "project", "health", "OFF_TRACK"),
    ("Unpaid orders", "order", "payment_status", "UNPAID"),
    ("Offline devices", "device", "status", "OFFLINE"),
)


SAVED_SEARCH_NAMES: tuple[tuple[str, str], ...] = (
    ("My overdue tasks", "task"),
    ("Critical open tickets", "ticket"),
    ("Enterprise customers at risk", "customer"),
    ("Projects off track", "project"),
    ("Unpaid orders over 30 days", "order"),
    ("Devices offline this week", "device"),
    ("High-value orders this quarter", "order"),
    ("Tickets breaching SLA", "ticket"),
    ("Recently churned customers", "customer"),
    ("Blocked tasks", "task"),
)
