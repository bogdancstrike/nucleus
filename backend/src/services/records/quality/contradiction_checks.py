"""Checks for states that cannot be true: a resolved ticket with no resolution time, a shipped order never paid."""

from __future__ import annotations

from sqlalchemy import func, select

from src.services.records.quality.checks import Check


def contradictions() -> list[Check]:
    """The data says two things that cannot both hold."""
    return [
        Check(
            key="ticket_resolved_without_moment",
            resource="ticket",
            title="Resolved with no moment of resolution",
            why=(
                "Every SLA figure, every resolution-time average and the whole "
                "support dashboard are computed from resolved_at. A ticket "
                "closed without one is invisible to all of them."
            ),
            fix="Reopen it and close it again, or set the date it was actually resolved.",
            severity="CRITICAL",
            filters={"status__in": "RESOLVED,CLOSED", "resolved_at__empty": "true"},
        ),
        Check(
            key="order_shipped_unpaid",
            resource="order",
            title="Shipped and never paid",
            why=(
                "The goods have gone and the money has not arrived. Revenue "
                "counts these as booked, so the ledger and the bank disagree."
            ),
            fix="Chase the payment, or mark the order refunded if it was written off.",
            severity="CRITICAL",
            filters={"fulfilment_status": "SHIPPED", "payment_status": "UNPAID"},
        ),
        Check(
            key="project_overspent",
            resource="project",
            title="Spent more than the budget",
            why=(
                "A project past its budget and still reported as on track is the "
                "single most expensive disagreement on the portfolio page."
            ),
            fix="Revise the budget, or change the reported health to match the money.",
            severity="CRITICAL",
            # Two columns compared, which the filter vocabulary deliberately
            # cannot express: a filter bar that could name a second column is a
            # query builder.
            predicate=lambda resource: resource.model.spent > resource.model.budget,
        ),
        Check(
            key="customer_duplicate_email",
            resource="customer",
            title="Two accounts, one email address",
            why=(
                "Whichever one a person opens is the one they update, and the "
                "other keeps its own history — so the account with the "
                "conversation on it is not the account with the orders."
            ),
            fix="Merge them, or correct whichever address was typed wrongly.",
            severity="CRITICAL",
            predicate=lambda resource: resource.model.email.in_(
                select(resource.model.email)
                .where(
                    resource.model.email.isnot(None),
                    resource.model.deleted_at.is_(None),
                )
                .group_by(resource.model.email)
                .having(func.count() > 1)
            ),
        ),
    ]
