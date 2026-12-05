"""Importing this package registers every table on `Base.metadata`.

Schema creation and the seed both rely on that: `create_all` can only build
what has been imported, and a model that no module happens to import is a table
that silently does not exist.
"""

from src.models.decisions.approvals import ApprovalRequest, ChangeRule  # noqa: F401
from src.models.assistant import (  # noqa: F401
    AiUsage,
    AssistantBrief,
    AssistantConversation,
    AssistantMessage,
)
from src.models.assistant_library import AssistantProject, AssistantPrompt  # noqa: F401
from src.models.platform.automation_graphs import (  # noqa: F401
    AutomationGraph,
    AutomationVersion,
    AutomationWait,
)
from src.models.base import Base  # noqa: F401
from src.models.business import (  # noqa: F401
    CalendarEvent,
    Customer,
    Device,
    Order,
    Project,
    Task,
    Ticket,
)
from src.models.collaboration.chat import ChatChannel, ChatMember, ThreadRead
from src.models.collaboration.wiki import DocLink, DocPage, DocRevision, DocSpace
from src.models.content import (  # noqa: F401
    Comment,
    EmailAttachment,
    EmailMessage,
    EmailTemplate,
    EmailThread,
    FileObject,
    Folder,
    Tag,
    TagLink,
)
from src.models.platform.developers import ApiExample  # noqa: F401
from src.models.decisions.forms import FormSubmission, IntakeForm  # noqa: F401
from src.models.identity import (  # noqa: F401
    Department,
    Group,
    LoginEvent,
    Organization,
    Region,
    Role,
    SecurityEvent,
    Team,
    User,
    UserSession,
    user_groups,
)
from src.models.insights import Insight  # noqa: F401
from src.models.work.kanban import Board, BoardCard, BoardLane  # noqa: F401
from src.models.content.knowledge import (  # noqa: F401
    KnowledgeChunk,
    KnowledgeCollection,
    KnowledgeDocument,
    KnowledgeQuestion,
)
from src.models.personal.onboarding import OnboardingStep, SampleRecord  # noqa: F401
from src.models.personal import (  # noqa: F401
    Dashboard,
    DashboardWidget,
    Favorite,
    NotificationPreference,
    RecentItem,
    Report,
    ReportDocument,
    ResourceShare,
    SavedSearch,
)
from src.models.work.planning import Sprint, SprintSnapshot, TaskDependency, TaskWatcher
from src.models.work.templates import TaskLaneSetting, TaskRecurrence, TaskTemplate
from src.models.platform import (  # noqa: F401
    ActivityEntry,
    AlertRule,
    AlertRuleFire,
    AlertRuleRun,
    Announcement,
    AnnouncementReceipt,
    ApiClient,
    ApiCredential,
    ApiRequestLog,
    AuditLog,
    BackgroundJob,
    FeatureFlag,
    ImportRun,
    Integration,
    Notification,
    ScheduledTask,
    ServiceHealth,
    SystemLog,
    SystemSetting,
)
from src.models.records_analytics import (  # noqa: F401
    Contract,
    CustomerHealth,
    CustomerHealthSnapshot,
    DashboardLink,
    HealthModel,
    MetricAnomaly,
    MetricWatch,
)
from src.models.decisions.sla import BusinessCalendar, SlaPolicy, TicketSla  # noqa: F401
from src.models.decisions.timekeeping import TimeEntry, Timesheet  # noqa: F401

__all__ = ["Base"]
