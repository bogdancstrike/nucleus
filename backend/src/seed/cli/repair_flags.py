"""The seed's repair flags: one per idempotent repair, with the help line `--help` prints.

Each flag runs the repair `cli.commands.COMMANDS` maps it to and exits. To add a
repair: write it in the matching `*_repairs` module, add its flag here and its
line in `COMMANDS`.
"""

from __future__ import annotations

#: (flag, help), in the order `--help` lists them.
REPAIR_FLAGS: tuple[tuple[str, str], ...] = (
    ('--sync-schema', 'add columns the model declares and the database lacks, and exit'),
    ('--sync-files', 'write the object bytes every seeded file points at, and exit'),
    ('--sync-exports', 'write the file every seeded export claims, and make its counts describe it'),
    ('--sync-imports', 'make every seeded import run describe a file that could exist'),
    ('--sync-favorites', 'move the old per-row is_favorite flags into the one favourites store'),
    ('--sync-tags', "make each record's tags array agree with its tag links"),
    ('--sync-searches', 'drop filter keys no dataset declares, and add the missing list views'),
    ('--sync-sessions', 'leave at most one current session per person, and only a live one'),
    ('--sync-roles', 'add any newly declared permissions to the built-in roles and exit'),
    ('--sync-settings', "update each setting's label, type, options and default, keeping chosen values"),
    ('--sync-mailboxes', "top each demo persona's inbox up to the guaranteed minimum"),
    ('--sync-org', "recount each department's headcount from the people actually in it"),
    ('--reset-flags', 'put every catalogue feature flag back at its seeded default, decisions included'),
    ('--sync-flags', 'create every catalogue feature flag, relabel them, reset never-touched ones to their default'),
    ('--sync-activity', 'give every organization at least one activity entry per dataset it has records for'),
    ('--sync-preferences', "fill in preference keys an account's stored blob predates, and expand collapsed sidebars"),
    ('--sync-health', 'give every monitored service a month of history, so the charts have something to draw'),
    ('--sync-jobs', 'add one job for any status the queue console can filter by and never match'),
    ('--sync-automations', 'repair automations whose condition or actions the engine cannot run'),
    ('--sync-reports', 'rewrite saved reports the analysis compiler would reject, and exit'),
    ('--sync-dashboards', 'reset dashboard and widget periods the analysis engine cannot read, and exit'),
    ('--sync-report-documents', 'add the seeded report documents (Report builder) that are missing, and exit'),
    ('--sync-folders', "rename sibling folders that share a name (three '2024's under one parent), and exit"),
    ('--sync-insights', 'add the seeded insights and their dashboard widget that are missing, and exit'),
    ('--sync-knowledge', 'add the seeded document collections (Ask your documents) that are missing, and exit'),
    ('--sync-assistant', 'add the seeded AI assistant conversations that are missing, and exit'),
    ('--sync-analytics', 'add customer health history, contracts, record version histories, metric watches and public dashboard links, and exit'),
    ('--sync-planning', 'add sprints with history, epics, dependencies, templates and recurring tasks, and exit'),
    ('--sync-collab', 'add the demo chat channels, wiki spaces and meeting notes that are missing, and exit'),
    ('--sync-approvals', 'add change rules and a queue of approval requests if missing, and exit'),
    ('--sync-time', 'add six weeks of time entries and timesheets if missing, and exit'),
    ('--sync-sla', 'add business calendars and SLA policies, applied to every ticket if missing, and exit'),
    ('--sync-forms', 'add intake forms and their submissions if missing, and exit'),
    ('--sync-workflows', 'give every automation its graph and add the demo canvas workflows with run history, and exit'),
    ('--sync-developers', 'add captured API examples and top up two weeks of API client usage, and exit'),
    ('--sync-onboarding', 'add onboarding progress for the demo personas, and exit'),
)
