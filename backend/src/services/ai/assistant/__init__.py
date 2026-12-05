"""The assistant (§41): conversations with history, and one streamed turn.
See docs/architecture/backend/assistant.md."""

from __future__ import annotations

from src.core.utils.facade import lazy

__getattr__, __dir__, __all__ = lazy(__name__, {
    "serializers": (
        "FEATURE", "MODES", "DEFAULT_TITLE", "MAX_MESSAGE", "HISTORY_TURNS", "MAX_ROUNDS",
        "TIME_LIMIT_NOTE", "conversation_dict", "message_dict", "sources_of",
    ),
    "conversations": ("_own", "list_conversations", "create_conversation", "update_conversation", "delete_conversation", "usage"),
    "conversation_fields": ("_mode", "_sources", "_title"),
    "prompting": (
        "GENERAL_PROMPT", "DATA_PROMPT", "DOCUMENTS_PROMPT", "_system", "_sse",
        "begin_turn", "system_prompt",
    ),
    "streaming": ("stream_turn",),
    "projects": (
        "project_dict", "list_projects", "get_project", "create_project", "update_project", "delete_project",
        "instructions_for",
    ),
    "prompts": ("prompt_dict", "list_prompts", "create_prompt", "update_prompt", "delete_prompt", "use_prompt"),
    "tool_switches": ("tools",),
    "library_fields": ("name_of", "text_of", "own", "project_id_of"),
    "compaction": ("compact", "_summarise", "SUMMARY_PROMPT"),
    "conversation_view": ("get_conversation", "conversation_context", "compact_now"),
    "harness": (
        "STYLES", "KEEP_RECENT", "settings_of", "personalise", "estimate_tokens", "since_summary", "history",
        "context_of",
    ),
})
