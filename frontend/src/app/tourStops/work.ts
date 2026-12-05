/** Tours of the pages where work is planned and moved: kanban, calendar, timeline, sprints, workflows, time, approvals, mail, chat and the wiki. */

import type { TourStop } from "@/app/tours";

export const workTours: Record<string, TourStop[]> = {
  "/chat": [
    {
      title: "Talk where the work is",
      description:
        "Channels for topics, direct messages for people, and every record's own thread — one set of rules for all of them, so a mention, a reaction or a file behaves the same in #engineering as on a ticket.",
    },
    {
      target: "chat-rail",
      title: "Unread is counted by the server",
      description:
        "The number beside a channel is how many lines other people wrote after you last read it, counted in the database from your read marker — so your laptop and your phone agree, and opening a channel on one clears it on the other.",
    },
    {
      target: "chat-search",
      title: "Search reaches only what you may read",
      description:
        "Searching looks through every public channel and the private ones you are in. A private room you are not in is not found at all — not even its name — because saying it exists is already telling.",
    },
    {
      target: "chat-composer",
      title: "Mentions notify, files travel with the message",
      description:
        "Type @ and a few letters to pick a colleague from the directory: they get a notification that opens this conversation. Files upload straight to storage before the message is sent, so nobody receives a link that does not work yet.",
    },
  ],
  "/docs": [
    {
      title: "The team's written memory",
      description:
        "Spaces hold a tree of pages; a page is a list of blocks, the same kind the report builder composes, so a live chart of tickets sits beside the paragraph that explains it. Every save is kept, and any version can be restored.",
    },
    {
      target: "docs-tree",
      title: "Drag to reorder or nest",
      description:
        "Drop a page between two others to reorder it, or onto a page to put it underneath. The tree refuses a drop that would put a page inside itself, which would otherwise lose a whole branch from view.",
    },
    {
      target: "docs-search",
      title: "Search reads the whole page",
      description:
        "Titles first, then the words inside every block — headings, lists, tables and checklists included. Meeting notes are pages too, so what was decided last Tuesday is one search away.",
    },
    {
      target: "new-page",
      title: "Start from a template",
      description:
        "Meeting notes, runbooks, specs and retrospectives each start with the sections people forget. Action items in meeting notes become real tasks with one click, and their status follows the task.",
    },
  ],
  "/timeline": [
    {
      title: "The work in time, and what it waits on",
      description:
        "Every task with dates is a bar from its start to its due date, read from the same rows as the board. Arrows are finish-to-start dependencies: the task at the arrowhead cannot start until the other ends.",
    },
    {
      target: "timeline-toolbar",
      title: "Group, zoom, narrow",
      description:
        "By project, epic or person; by day, week, month or quarter. The address keeps the view, so a link opens the same chart. The critical path is the chain of linked work with no slack — if any of it slips, the end date slips.",
    },
    {
      target: "gantt",
      title: "Drag to reschedule, drag to link",
      description:
        "Drag a bar to move it and its ends to change its dates; drag the dot at a bar's end onto another bar to make that one wait on it. A move that breaks a dependency is saved and flagged, with an offer to shift everything downstream.",
    },
  ],
  "/sprints": [
    {
      title: "Backlog, sprints and how they went",
      description:
        "A ranked backlog, time boxes drawn from it, the running sprint's board, and the burndown and velocity that say how each one went.",
    },
    {
      target: "sprint-planning",
      title: "Planning is dragging",
      description:
        "Drag work from the backlog into a sprint, back again, or up and down to rank it — one drag engine, the board's. The capacity bar turns amber when a sprint holds more points than the team expects to finish.",
    },
    {
      target: "sprints-tabs",
      title: "Board and reports",
      description:
        "Starting a sprint freezes its commitment; completing it carries unfinished work over. The burndown reads one snapshot a day, written by the scheduler, so a flat week then a cliff shows as exactly that.",
    },
  ],
  "/kanban": [
    {
      title: "Boards you keep, over the same tasks",
      description:
        "Not a second copy of the work. A board is a saved way of looking at tasks — which ones, in which lanes — and moving a card moves the task, so /tasks and a board can never disagree.",
    },
    {
      target: "board-picker",
      title: "One board per way of working",
      description:
        "A triage board and a sprint board are the same records under two arrangements. Keeping both means neither team has to bend their lanes to fit the other's.",
    },
    {
      target: "kanban-board",
      title: "A drop is a write, and it says so",
      description:
        "The card moves under your cursor, the lane accepts it, and the change is sent. If the server refuses — somebody else closed it, your role may not — the card goes back and you are told why, rather than a board that looks changed and is not.",
    },
    {
      target: "add-lane",
      title: "Lanes come from the status vocabulary",
      description:
        "A lane is a declared status, not a free-text column: a board with a lane called “nearly done” is a board whose cards are in a state no report can count. The vocabulary is the server's, so every board reads the same statuses.",
    },
  ],

  "/calendar": [
    {
      title: "The month, the week, the day, the list",
      description:
        "Four readings of the same events, chosen by what you are doing: a month for “when is it”, a week for “will it fit”, a day for “what is next”, an agenda for “what is coming at all”.",
    },
    {
      target: "calendar-view",
      title: "The view is in the address",
      description:
        "So is the date you are looking at. A calendar you cannot link somebody to is a calendar you describe over a call — this one you paste, and they land on the same week.",
    },
    {
      target: "cal-title",
      title: "Moving is keyboard-first",
      description:
        "The arrows step by whatever the current view is — a month in month, a week in week — and Today returns. A calendar that always stepped by a month would make the week view unusable with the keyboard.",
    },
    {
      target: "new-event",
      title: "Clashes are shown before you save",
      description:
        "An event overlapping something already in your day is pointed out while the form is open, not after. It is a warning rather than a refusal: double-booking on purpose is a real thing people do.",
    },
    {
      target: "calendar-month",
      title: "Drag an event to move it",
      description:
        "Or focus one and use the arrow keys — left and right for a day, up and down for a week, which is faster than the mouse for “next Tuesday”. The time of day and the length come with it. A repeating event will not move: the platform stores the rule and expands it, so shifting one appearance would shift them all.",
    },
    {
      target: "calendar-pane",
      title: "An event opens beside the calendar",
      description:
        "Reading one should not cost your place in the month. The pane carries the attendees, the responses and the recurrence, and the calendar behind it stays where it was.",
    },
  ],

  "/workflows": [
    {
      title: "When this happens, do that",
      description:
        "Automations run on the server against the same vocabulary the rest of the platform uses, so a rule about “high severity” means what the ticket page means by it rather than matching a string.",
    },
    {
      target: "automation-list",
      title: "It says when each one last fired",
      description:
        "An automation that has never fired is either waiting for something rare or quietly broken, and the two look identical without a count. The run history is on the rule, beside the condition that was supposed to trigger it.",
    },
    {
      target: "new-automation",
      title: "Rehearsed before it is armed",
      description:
        "The wizard runs the condition against real records and shows what would have happened, without doing any of it. An automation whose first run is its first test is an automation that emails four hundred people.",
    },
    {
      target: "build-on-canvas",
      title: "Or draw it as a graph",
      description:
        "The canvas edits the same stored definition as the wizard, and adds what a sentence cannot say: if/else branches, waits, approvals and triggers on a record being created or a field changing. Every change is a draft until you publish it, and every publish is a version you can restore.",
    },
  ],

  // Time & decisions
  "/time": [
    { title: "Where your hours went", description: "A timer, a typed duration or a cell in the week grid all end as minutes on one row — so every total on this page is the same sum." },
    { target: "week-grid", title: "Type straight into the week", description: "1.5, 1:30 or 90m. Time a timer recorded stays as it was; a cell only adds or removes the difference." },
    { target: "week-submit", title: "Submit the week", description: "It goes to your manager's approvals inbox and locks until it is approved or sent back with a reason." },
    { target: "week-total", title: "By person, project, customer", description: "The same entries, grouped — and exported as CSV or Excel under exactly the filters on screen." },
  ],
  "/approvals": [
    { title: "One queue for every decision", description: "Timesheets, access requests, edits a rule held back, reports somebody wants to publish — whatever you may decide, and nothing you may not." },
    { target: "approvals-list", title: "Age and promise", description: "Each request has an answer-by time; overdue ones say so in red rather than waiting to be noticed." },
    { target: "approvals-bulk-approve", title: "Many at once", description: "Select several and approve or reject them with one comment; any that cannot be decided say why, and the rest go through." },
  ],
  "/mail": [
    {
      title: "Three panes, and the page never scrolls",
      description:
        "Folders, conversations, and the one being read — each scrolls inside itself. Where the reading pane sits is yours to choose, under Preferences.",
    },
    {
      target: "mail-list",
      title: "A row is a conversation",
      description:
        "Not a message: a five-message thread would otherwise look like five problems. Unread is weight and a rule on the edge, never colour alone.",
    },
    {
      target: "mail-rail",
      title: "Every count is the server's",
      description:
        "The unread numbers are recomputed from rows whenever anything changes. A badge this page decremented itself would drift, and a wrong unread count is the most irritating bug a mailbox can have.",
    },
  ],
};
