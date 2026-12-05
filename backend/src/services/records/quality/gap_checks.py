"""Checks for gaps somebody should close, and the facts worth publishing about the data."""

from __future__ import annotations

from src.services.records.quality.checks import Check, SILENT_DEVICE_DAYS, STALE_CONTACT_DAYS, _relative


def gaps() -> list[Check]:
    """Something is missing that somebody should supply."""
    return [
        Check(
            key="ticket_unassigned_open",
            resource="ticket",
            title="Open and unassigned",
            why="Nobody is working on it, and the clock is running against the SLA.",
            fix="Assign it, or close it if it was raised in error.",
            filters={"status__not_in": "RESOLVED,CLOSED", "assignee_id__empty": "true"},
        ),
        Check(
            key="task_overdue_open",
            resource="task",
            title="Past its due date and not finished",
            why=(
                "A plan nobody has revised is a plan nobody believes. These are "
                "the rows that make a delivery date meaningless."
            ),
            fix="Move the date, finish the work, or cancel it.",
            filters={"status__not_in": "DONE,CANCELLED", "due_date__before": _relative(0)},
        ),
        Check(
            key="task_unassigned",
            resource="task",
            title="Nobody assigned",
            why="Work with no owner is work nobody has agreed to do.",
            fix="Assign it to somebody, or put it back in the backlog.",
            filters={"assignee_id__empty": "true", "status__not_in": "DONE,CANCELLED"},
        ),
        Check(
            key="customer_no_manager",
            resource="customer",
            title="No account manager",
            why=(
                "Nobody owns the relationship, so nobody is told when it goes "
                "quiet — and the revenue on the page has no name against it."
            ),
            fix="Assign an account manager.",
            filters={"account_manager_id__empty": "true"},
        ),
        Check(
            key="project_no_owner",
            resource="project",
            title="No owner",
            why="A project with no owner has nobody to ask about it.",
            fix="Set an owner.",
            filters={"owner_id__empty": "true"},
        ),
        Check(
            key="order_no_customer",
            resource="order",
            title="Not attached to a customer",
            why=(
                "It cannot be invoiced, it is missing from the account's "
                "history, and it counts towards revenue nobody can attribute."
            ),
            fix="Attach the customer, or delete the order if it was a test.",
            filters={"customer_id__empty": "true"},
        ),
        Check(
            key="device_never_seen",
            resource="device",
            title="Never reported in",
            why=(
                "It is on the asset register and has never spoken to the "
                "platform, so nothing here knows whether it exists."
            ),
            fix="Commission it, or take it off the register.",
            filters={"last_seen_at__empty": "true"},
        ),
    ]


def facts() -> list[Check]:
    """Not wrong, but worth knowing."""
    return [
        Check(
            key="device_silent",
            resource="device",
            title=f"Silent for more than {SILENT_DEVICE_DAYS} days",
            why=(
                "A device that has stopped reporting looks healthy on every "
                "chart, because the last thing it said was that it was fine."
            ),
            fix="Check it is powered and on the network.",
            severity="INFO",
            filters={"last_seen_at__before": _relative(SILENT_DEVICE_DAYS)},
        ),
        Check(
            key="customer_stale_contact",
            resource="customer",
            title=f"Not contacted in {STALE_CONTACT_DAYS} days",
            why=(
                "An account nobody has spoken to in six months is an account "
                "that renews by accident or not at all."
            ),
            fix="Get in touch, and record it.",
            severity="INFO",
            filters={"last_contact_at__before": _relative(STALE_CONTACT_DAYS)},
        ),
        Check(
            key="customer_no_email",
            resource="customer",
            title="No email address",
            why="Nothing the platform sends can reach them.",
            fix="Add an address.",
            severity="INFO",
            filters={"email__empty": "true"},
        ),
    ]
