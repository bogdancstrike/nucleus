"""The Data-mode tools by name, with the label a settings screen shows.

Kept free of imports so the preference vocabulary can validate
`assistant.tools_off` against it without loading the tools themselves;
`tests/test_assistant_library_tools.py` checks it names exactly the tools defined.
"""

from __future__ import annotations

TOOL_LABELS: dict[str, str] = {
    "search_records": "Search records",
    "count_records": "Count and group records",
    "get_record": "Open a record",
    "global_search": "Search everything",
    "search_documents": "Search documents",
}

TOOL_NAMES: tuple[str, ...] = tuple(TOOL_LABELS)
