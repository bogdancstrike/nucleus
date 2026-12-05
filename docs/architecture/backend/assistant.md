# The assistant (§41): conversations with history, and one streamed turn

The assistant (§41): conversations with history, and one streamed turn.

A conversation belongs to one person and is readable by nobody else. Each has
a mode — ``general`` (a plain assistant) or ``data`` (it may call the
read-only tools in `assistant_tools`, with its owner's permissions) — that can
be switched between turns; every message records the mode it was written in.

A turn is streamed as server-sent events:

    event: start   data: {"message_id": …, "user_message": {…}}
    event: delta   data: {"text": "…"}
    event: tool    data: {"name": …, "summary": …}
    event: done    data: {"message": {…}}          (the saved assistant turn)
    event: error   data: {"message": "…", "code": …}

If the reader stops it — closes the request — the words already written are
saved with status ``stopped``, so the history shows what they saw.

## Projects, saved prompts, tool switches and the meter

A **project** (`assistant_projects`) groups a person's conversations under
instructions of its own; a conversation's `project_id` is nullable and set to
NULL when its project is deleted, so deleting a project never deletes a
conversation. Its instructions go into the system prompt after the person's
own, fenced the same way and ranked below the platform's rules — they shape
answers, they cannot widen what the tools may read.

A **saved prompt** (`assistant_prompts`) is text somebody sends again; `use`
stamps `used_at`, and the list is ordered by it.

**Tool switches** are the `assistant.tools_off` preference, validated against
the tool names in `services/ai/tools/tool_names.py`; a turn leaves the
switched-off tools out of the definitions it sends.

The **context meter** counts the whole system prompt (rules, style, both sets
of instructions, the OpenUI catalogue) beside the history, because that is in
every call.

`ai.external_media` (admin setting, default on) is served as
`features.external_media` by `/meta/app`; off, the SPA loads no OpenStreetMap
tiles or Wikipedia photos.
