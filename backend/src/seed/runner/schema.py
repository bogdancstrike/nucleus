"""Bootstrapping, stamping, comparing and dropping the schema."""

from __future__ import annotations


from src.seed import schema
from src.seed.runner.schema_state import stamp_head

#: (table attribute on World) in an order that satisfies every foreign key.
#: SQLAlchemy sorts mappers itself, but ordering here keeps the flush
#: predictable and makes the dependency chain readable in one place.
INSERT_ORDER: tuple[str, ...] = (
    # identity
    "regions", "roles", "organizations", "departments", "teams", "groups",
    "users", "sessions", "login_events", "security_events",
    # business
    "customers", "projects", "tasks", "tickets", "orders", "devices",
    "calendar_events",
    # content
    "tags", "folders", "files", "email_templates", "email_threads",
    "email_messages", "email_attachments", "comments", "tag_links",
    # platform operations
    "system_settings", "service_health", "feature_flags", "integrations",
    "scheduled_tasks", "background_jobs", "api_clients", "api_credentials",
    "api_request_logs", "alert_rules", "import_runs", "audit_logs",
    "activity_entries", "system_logs", "notifications",
    "announcements", "announcement_receipts",
    # personalization
    "notification_preferences", "saved_searches", "resource_shares",
    "dashboards", "dashboard_widgets", "reports", "favorites",
    "recent_items",
    # Boards after their cards' assignees exist, and lanes before the cards
    # that point at them.
    "kanban_boards", "kanban_lanes", "kanban_cards",
)


#: (World attribute, column) pairs whose value points at a row in a table that
#: is inserted later, or at the same table further down the list.
DEFERRED_LINKS: tuple[tuple[str, str], ...] = (
    ("users", "manager_id"),
    ("departments", "manager_id"),
    ("teams", "lead_id"),
)


def bootstrap_schema(engine) -> None:
    """Create every table. Importing `src.models` is what registers them.

    `create_all` is silent about a table that already exists but has since
    grown a column in the model, which is how a running database ends up
    refusing every INSERT. So the drift is reported here rather than
    discovered later; applying it is `--sync-schema`, deliberately, because an
    unannounced ALTER on somebody's database is not a boot step.

    A first `docker compose up` should not need a second command, so the
    schema is still built from the models here rather than by running the
    migrations — and then **stamped**, so the database says which revision it
    is at. Without the stamp a database that already has every table is a
    database Alembic believes is empty, and the first `make migrate` on it
    tries to create all fifty-seven tables again.
    """
    import src.models as models

    models.Base.metadata.create_all(engine)
    stamp_head(engine)

    remaining = schema_drift(engine)
    if remaining:
        from framework.commons.logger import logger as log

        log.warning(
            "the database is behind the model: "
            + "; ".join(str(item) for item in remaining)
            + " — run 'python -m src.seed --sync-schema'",
            "yellow",
        )


def schema_drift(engine) -> list[schema.Drift]:
    """What the model declares and the database does not have."""
    import src.models as models

    return [item for item in schema.drift(engine, models.Base.metadata) if item.column]


def sync_schema(engine) -> list[schema.Drift]:
    """Add the missing columns that can be added without losing data."""
    import src.models as models

    return schema.reconcile(engine, models.Base.metadata)
