/** Tours of the starting points: home, onboarding, the assistant and the AI pages, developers, and the showcase of components and templates. */

import type { TourStop } from "@/app/tours";

export const startTours: Record<string, TourStop[]> = {
  "/onboarding": [
    {
      title: "A tour of Nucleus",
      description:
        "One stop per feature: what it does, when to reach for it, an example — and a preview of the page drawn by its own components with sample data.",
    },
    {
      target: "guide-current",
      title: "Each stop goes straight there",
      description:
        "Open the page, or take its own page tour; Back and Next walk the stops, and what you have seen is remembered for next time. Stops your role cannot open are left out.",
    },
  ],
  "/developers": [
    {
      title: "The API, read from the platform itself",
      description:
        "Every endpoint here comes from the route table the server mounts, its permission from the guard the handler really checks, and its response shape from a real answer — so the reference cannot describe an API that is not there.",
    },
    {
      target: "api-index",
      title: "Search by path, purpose or permission",
      description:
        "Type a word from the path, the description or a permission like automations.manage. Each endpoint shows curl, JavaScript and Python with your session or an API key, ready to copy.",
    },
    {
      target: "developer-tabs",
      title: "Try it, then watch it",
      description:
        "The console sends a real request with your session or a client's key and shows status, time and body. Usage charts every keyed call per client — requests, errors, latency and the busiest routes.",
    },
  ],
  "/home": [
    {
      title: "What is waiting for you",
      description:
        "This page answers one question — what needs you today — and nothing else. The organisation's numbers are on the dashboard, one press away, because a landing page that opens on revenue is one people scroll past every morning.",
    },
    {
      target: "waiting",
      title: "Only what is actually waiting",
      description:
        "A count of nought is not drawn at all. A row of zeroes teaches you to stop looking at the strip, and then the one that is not zero is invisible too. Each tile opens exactly the rows it counted.",
    },
    {
      target: "home-shortcuts",
      title: "The doors",
      description:
        "Destinations, not create buttons — a tile reading “New email” that lands on an inbox is a lie you fall for once. Only the ones your role can open are here.",
    },
    {
      target: "home-recents",
      title: "Where you were",
      description:
        "Most mornings begin by reopening yesterday. The visit count is what separates a place you work from one you wandered into once.",
    },
  ],

  "/ai/insights": [
    {
      title: "A question, answered as a page",
      description:
        "Ask about your records and the AI builds a small page from a fixed set of components — numbers, charts, tables, lists, notes. It never types a number itself: every figure is a query run as you, with your permissions.",
    },
    {
      target: "insight-ask",
      title: "Ask, or start from a suggestion",
      description:
        "Suggestions are written by hand for each dataset you can read, open instantly and use no AI at all. A question of your own is answered by the model, which looks at the data before it lays out the page.",
    },
    {
      target: "insight-gallery",
      title: "Saved insights stay current",
      description:
        "Refreshing re-runs the queries behind a saved insight — the model is not asked again. Pin the ones you open often, share them, or put one on a dashboard where it refreshes every time the dashboard opens.",
    },
  ],
  "/ai/documents": [
    {
      title: "Answers from your files, cited to the page",
      description:
        "Every answer is written only from the documents in the collection, and every claim carries a numbered citation. A question the documents do not answer gets that answer, not a guess.",
    },
    {
      target: "library-overview",
      title: "Every collection, and what needs a look",
      description:
        "Each card says how many of its files are ready to ask, still being read, or failed. Press the failures to open the collection on just those, with the reason each one failed.",
    },
    {
      target: "collection-list",
      title: "A collection is an audience",
      description:
        "Private, shared with chosen people, or open to everyone — the same sharing as a dashboard. Questions are answered only from collections you may see, decided in the database before anything reaches the model.",
    },
    {
      target: "collection-tabs",
      title: "Look after the files, or ask",
      description:
        "Documents are read in the background: converted with their page numbers kept, split into passages and indexed. Each file shows where its reading stands, and why if it failed; rename it, move it to another collection or read it again.",
    },
    {
      target: "ask-input",
      title: "Follow-ups stay in the conversation",
      description:
        "Ask \"and the deadline?\" after a question and it is read as part of the same conversation. Press a citation to open the file at that page with the passage marked.",
    },
  ],
  "/showcase/components": [
    {
      title: "The parts, with their rules attached",
      description:
        "A gallery of components without the rules is one somebody reads, picks whatever looks right from, and the product gains a fifth kind of grey. Each shelf here says what the part is for and when not to use it.",
    },
    {
      target: "feature-shelf",
      title: "Every capability, with a working example",
      description:
        "Not screenshots. These are live components against the same API the pages use, so a part that has stopped working stops working here — which is the point of keeping it.",
    },
    {
      target: "open-palette",
      title: "The button vocabulary, shown as four roles",
      description:
        "Primary, secondary, quiet and destructive. Described in a document, four roles become five; shown side by side, the missing one is visible. A test asserts no page uses a type outside these.",
    },
    {
      target: "coverage-gap",
      title: "It admits what is not here",
      description:
        "A gallery claiming complete coverage and quietly omitting three components is worse than one that lists the gaps. The list is generated from the declaration rather than maintained by hand.",
    },
  ],

  "/showcase/templates": [
    {
      title: "The shapes this template gives you",
      description:
        "Every layout, with a wireframe on the product's own twelve-column grid, what it is built from, and — the half most galleries omit — when it is the wrong answer.",
    },
  ],
  "/assistant": [
    {
      title: "An assistant that knows where it is",
      description:
        "Ask anything in General mode. Switch a conversation to Data and it reads your records to answer — through the same permissions you have, so it can never show you a row you could not open yourself.",
    },
    {
      target: "assistant-rail",
      title: "Every conversation is kept",
      description:
        "Past conversations stay here, newest first, private to you. Search finds a word said anywhere in one, not just its title; rename or delete from the menu beside each.",
    },
    {
      target: "assistant-mode",
      title: "General or Data, per conversation",
      description:
        "Data mode lets the assistant search, count and open records, and every answer lists the records it used as links. General mode never touches your data, which makes it the right place for drafting and explaining.",
    },
    {
      target: "assistant-input",
      title: "Ask, stop, ask again",
      description:
        "Answers stream in as they are written. Stop keeps what was written so far; the arrow under the last answer asks the same question again. ⌘J opens this assistant beside any page.",
    },
  ],
};
