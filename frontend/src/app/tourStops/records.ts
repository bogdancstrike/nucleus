/** Tours of the record pages and the find pages: each dataset's list, the grid, compare, contracts and customer health, and global search, the catalogue and the relationship explorer. */

import type { TourStop } from "@/app/tours";

export const recordsTours: Record<string, TourStop[]> = {
  // Records & analytics (§12, §13, §18, §22).
  "/customers/health": [
    {
      title: "Health is a reasoned number",
      description:
        "Every customer gets a 0–100 score from four weighted signals — support tickets, orders, usage and renewal — recomputed daily, so a slide shows up here weeks before it shows up as a lost renewal.",
    },
    {
      target: "health-list",
      title: "Open one to see why",
      description:
        "Each row opens the customer's Health tab, where the score is broken down signal by signal with the facts behind it — three escalations, no order in four months — rather than asking you to trust a colour.",
    },
    {
      target: "health-model-open",
      title: "The model is yours to tune",
      description:
        "Weights and cut-offs live in one place, are audited when they change, and rescore every customer at once — so a disagreement about what healthy means is settled in a setting, not in a spreadsheet.",
    },
  ],
  "/contracts": [
    {
      title: "Renewals worked as a pipeline",
      description:
        "Every customer agreement with an end date moves from upcoming through negotiation to committed, renewed or churned — and each move is audited, so the contract's history reads like any record's.",
    },
    {
      target: "contract-board",
      title: "Drag to move, the forecast follows",
      description:
        "Moving a card sets its stage and the stage's probability; the forecast weights every open contract by it, and a card whose customer's health is low is flagged at risk wherever it appears.",
    },
    {
      target: "contract-new",
      title: "Documents belong with the contract",
      description:
        "A new contract gets a folder in Files on its first upload, so the signed copy and the order form are one click from the renewal and still findable by anyone browsing the file store.",
    },
  ],
  "/grid": [
    {
      title: "A list as a spreadsheet",
      description:
        "Every record list opens as a grid: edit cells in place, paste a block straight from Excel or a CSV, fill down, undo — and nothing is written until you save, all rows in one call.",
    },
    {
      target: "record-grid",
      title: "Pasted values are checked as they land",
      description:
        "Each pasted cell is converted to its column's type — currency, separators, status labels, several date formats — and a cell that cannot be is marked red with the reason before anything is sent.",
    },
    {
      target: "grid-save",
      title: "The server has the last word per cell",
      description:
        "Saving goes through the same bulk API and the same validation a form uses; a value the server refuses comes back onto the exact cell, and everything else is saved and audited row by row.",
    },
  ],
  "/compare": [
    {
      title: "Two records, side by side",
      description:
        "Reached from a list by ticking rows rather than from the menu, because comparing starts with having found something. One page for every dataset — six comparison routes would be six pages to keep in step.",
    },
    {
      target: "compare-show",
      title: "Differences first, or everything",
      description:
        "Forty identical fields between two records is forty rows of noise around the three that differ. Showing only what differs is the default; everything is one press away for when the absence of a difference is the finding.",
    },
    {
      target: "compare-table",
      title: "Fields from the declaration, not from the rows",
      description:
        "The columns are what the dataset says it has, so a field that is empty on both records still appears. A comparison built from the keys present in the data would silently omit exactly the field you were checking for.",
    },
    {
      target: "compare-identical",
      title: "“No differences” is an answer",
      description:
        "Said plainly rather than rendered as an empty table. An empty table reads as a page that failed to load, and the two need to be distinguishable at a glance.",
    },
  ],

  "/find/global": [
    {
      title: "One box, every dataset",
      description:
        "Searched on the server across everything your role can read, rather than each module offering its own box over its own rows. What comes back is grouped by what it is, because “Vanguard” is a customer and a project and a ticket.",
    },
    {
      target: "global-total",
      title: "The count is over everything matched",
      description:
        "Not over what is drawn. A search that showed ten results and no total leaves you unable to tell a precise answer from the first page of a vague one.",
    },
    {
      target: "global-hit",
      title: "The match is shown in context",
      description:
        "With the matched words marked in the line they were found in, so you can see *why* a row came back. A list of names with no context is a list you open one by one.",
    },
  ],

  "/find/catalog": [
    {
      title: "What this platform knows about, declared",
      description:
        "Every dataset, its fields, their types and what may be filtered, sorted or grouped by. This is the same declaration the explorer, the analysis endpoint and the report builder read — so it is documentation that cannot go stale.",
    },
    {
      target: "catalog",
      title: "Read it before composing a question",
      description:
        "A field that is not marked filterable is one no screen will offer you, and knowing that here saves composing a query that cannot be asked. Each entry links to the dataset in the explorer.",
    },
  ],

  "/find/relationships": [
    {
      title: "How the records connect",
      description:
        "The same graph the platform's own foreign keys describe, drawn rather than described. A schema diagram in a document is out of date the first time somebody adds a column.",
    },
    {
      target: "relationship-view",
      title: "Force-directed, so shape means something",
      description:
        "Records that reference each other pull together, so a cluster is a genuine neighbourhood rather than an arrangement somebody chose. Dragging a node pins it, which is how you read one thread out of a knot.",
    },
    {
      target: "analysis-view",
      title: "The numbers behind the picture",
      description:
        "Communities, how strongly they hold together, and which records bridge between them. A graph is persuasive and hard to quote; these are the figures you can put in a sentence.",
    },
  ],

  "/projects": [
    {
      title: "Delivery, schedule and budget on one row",
      description:
        "Three numbers that only mean something together: a project at ninety per cent delivered, eighty per cent through its schedule and a hundred and ten per cent through its budget is a sentence, and three separate columns are not.",
    },
    {
      target: "project-table",
      title: "The gap is named, not left to be computed",
      description:
        "The page says which projects are behind and by how much, rather than presenting the inputs and trusting everybody to do the subtraction the same way.",
    },
    {
      target: "entity-metrics",
      title: "Measured over what you filtered to",
      description:
        "Every dataset declares its own headline figures, and they are computed on the server over the whole filtered set — not over the rows on this page. Filtering to one department gives that department's numbers.",
    },
  ],

  "/tickets": [
    {
      title: "A queue read against its clock",
      description:
        "A ticket has four timestamps and one thing that matters: whether it is going to breach. The standing is computed from the clock rather than left as four columns to compare in your head.",
    },
    {
      target: "sla-filter",
      title: "SLA gets a control of its own",
      description:
        "Because it is why the page is open. Breached, at risk, and comfortable are the three answers anybody triaging actually wants, and burying them in a general filter makes the common case the slow one.",
    },
    {
      target: "ticket-queue",
      title: "Severity is colour; everything else is not",
      description:
        "A row is not tinted because tinting looks busy. Colour here carries one meaning, which is what keeps it readable when half the queue is urgent.",
    },
  ],

  "/customers": [
    {
      title: "An account, not seven columns",
      description:
        "Customers are read as cards because that is how people hold them in mind — a name, a size, a state and a recent history — rather than as a row you decode left to right.",
    },
    {
      target: "customer-grid",
      title: "Each card is a starting point",
      description:
        "The orders, the tickets and the projects belonging to an account are one press from its card. That link is the reason this page exists rather than a filter on every other page.",
    },
  ],

  "/orders": [
    {
      title: "Paid and fulfilled are two questions",
      description:
        "An order can be one and not the other, and a single “status” column that had to choose between them would be a column that lies about half the ledger. They are separate here, and filterable separately.",
    },
    {
      target: "order-ledger",
      title: "The total is the server's",
      description:
        "Summed over everything the filters matched rather than over the rows drawn, so it does not change as you page. A total that only covered the visible page is a number somebody quotes by accident.",
    },
    {
      target: "entity-total",
      title: "Peek without leaving the ledger",
      description:
        "Opening a row shows it beside the list and puts it in the address, so you can send somebody the row you are looking at. Reading twenty orders should not cost twenty navigations.",
    },
  ],

  "/devices": [
    {
      title: "A fleet, by what it is doing",
      description:
        "Devices are grouped by state rather than listed alphabetically, because the question is almost never “where is this one” and almost always “what is not reporting”.",
    },
    {
      target: "device-fleet",
      title: "Last seen is the column that matters",
      description:
        "A device that has not checked in is the finding; its model and its location are context for that finding. The page is ordered to put the first thing first.",
    },
  ],

  "/tasks": [
    {
      title: "Where the work is piled up",
      description:
        "Each lane is its own query, counted by the server — so “12 blocked” is the whole dataset and not the twelve rows that happen to be loaded.",
    },
    {
      target: "task-board",
      title: "Dragging says what it will do",
      description:
        "Pick a card up: the target lane is named, a slot opens where the card will land, and the lane it came from says “back where it was”. The move is applied straight away and taken back if the server refuses it.",
    },
  ],
};
