"""The repair commands, in the order `main` tries them: the first whose flag is set runs."""

from __future__ import annotations

from typing import Callable

from src.seed.cli import analytics_repairs, content_repairs, people_repairs, platform_repairs, work_repairs

#: (flags, command): a command runs when any of its flags is set.
COMMANDS: tuple[tuple[tuple[str, ...], Callable[..., int]], ...] = (
    (('sync_schema',), platform_repairs.sync_schema),
    (('sync_analytics',), analytics_repairs.sync_analytics),
    (('sync_workflows',), work_repairs.sync_workflows),
    (('sync_developers',), work_repairs.sync_developers),
    (('sync_onboarding',), work_repairs.sync_onboarding),
    (('sync_planning',), work_repairs.sync_planning),
    (('sync_approvals', 'sync_time', 'sync_sla', 'sync_forms'), work_repairs.sync_approvals),
    (('sync_files',), content_repairs.sync_files),
    (('sync_exports',), content_repairs.sync_exports),
    (('sync_imports',), content_repairs.sync_imports),
    (('sync_favorites',), people_repairs.sync_favorites),
    (('sync_tags',), content_repairs.sync_tags),
    (('sync_searches',), analytics_repairs.sync_searches),
    (('sync_sessions',), people_repairs.sync_sessions),
    (('sync_roles',), people_repairs.sync_roles),
    (('sync_reports',), analytics_repairs.sync_reports),
    (('sync_automations',), work_repairs.sync_automations),
    (('sync_mailboxes',), content_repairs.sync_mailboxes),
    (('sync_org',), people_repairs.sync_org),
    (('sync_flags', 'reset_flags'), platform_repairs.sync_flags),
    (('sync_activity',), people_repairs.sync_activity),
    (('sync_preferences',), people_repairs.sync_preferences),
    (('sync_dashboards',), analytics_repairs.sync_dashboards),
    (('sync_report_documents',), analytics_repairs.sync_report_documents),
    (('sync_folders',), content_repairs.sync_folders),
    (('sync_insights',), analytics_repairs.sync_insights),
    (('sync_knowledge',), content_repairs.sync_knowledge),
    (('sync_assistant',), analytics_repairs.sync_assistant),
    (('sync_collab',), content_repairs.sync_collab),
    (('sync_health',), platform_repairs.sync_health),
    (('sync_jobs',), platform_repairs.sync_jobs),
    (('sync_settings',), platform_repairs.sync_settings),
)
