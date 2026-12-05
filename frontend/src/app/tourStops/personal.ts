/** Tours of the reader's own pages: activity, notifications, announcements, favourites, settings and profile. */

import type { TourStop } from "@/app/tours";

export const personalTours: Record<string, TourStop[]> = {
  "/activity": [
    {
      title: "One thread through everything that happened",
      description:
        "Every write in the platform lands here — records, comments, files, shares — in one order, rather than each module keeping its own history that only its own page can read.",
    },
    {
      target: "activity-kinds",
      title: "Filter by what happened, not by where",
      description:
        "The kinds come from the server's own vocabulary, so this list cannot offer a kind the query would reject. Narrowing to “deleted” across every dataset is the question this page exists to answer.",
    },
    {
      target: "activity-actor",
      title: "A person, across modules",
      description:
        "Choosing somebody shows their whole day rather than their day in one dataset. That is the difference between an audit trail and a page of separate logs — and it is why the actor is a filter rather than a column you scan.",
    },
    {
      target: "activity-feed",
      title: "Each entry points at the record",
      description:
        "An entry you cannot open is a sentence about something you then have to go and find. Every row here carries the link, and the record it names is the one the entry was written about.",
    },
  ],

  "/notifications": [
    {
      title: "Everything that wanted your attention",
      description:
        "The centre of record for interruptions. A pop-up is a nudge that disappears; this is where the ones you missed are still waiting, which is why the two are separate settings in your preferences.",
    },
    {
      target: "unread-count",
      title: "Unread is a state, not a style",
      description:
        "The count is the server's, over everything rather than over the page you are looking at. Marking one read is applied at once and put back if the server refuses — so the number never disagrees with what you can see.",
    },
    {
      target: "live-status",
      title: "It says whether it is listening",
      description:
        "New notifications arrive over a live connection. When that connection drops the page says so and falls back to asking periodically, rather than going quiet and letting you believe nothing has happened.",
    },
    {
      target: "group-count",
      title: "Grouped by what caused them",
      description:
        "Twelve rows about one import is twelve interruptions about one event. They collapse into the thing that caused them, and the count is what tells you whether it is worth opening.",
    },
  ],

  "/announcements": [
    {
      title: "What the organisation is telling everybody",
      description:
        "Not notifications: a notification is addressed to you because of something you did, and an announcement is addressed to everybody because of something the organisation decided. The two have different lifetimes and different screens.",
    },
    {
      target: "announcement-board",
      title: "Published, and still inside its window",
      description:
        "An announcement carries a start and an end. One whose window has passed is not deleted — it is out of the board and still in the history, because “what were we told in March” is a real question.",
    },
    {
      target: "announcement-categories",
      title: "Category decides how loudly it lands",
      description:
        "A maintenance notice and a policy change are not the same interruption. The category drives the banner's weight and whether it can be dismissed, which is why it is chosen when the announcement is written rather than styled afterwards.",
    },
    {
      target: "announcement-history",
      title: "Including the ones nobody can see",
      description:
        "Drafts, scheduled ones and expired ones, for whoever may write them. A board that only showed what is live would give an author no way to check that tomorrow's notice exists and says the right thing.",
    },
  ],

  "/favorites": [
    {
      title: "Two lists, and only one of them is yours to keep",
      description:
        "Bookmarks are what you starred. Recents are where you have been, kept automatically. Mixing them would mean losing a deliberate mark under a week of wandering.",
    },
    {
      target: "bookmarks-table",
      title: "A star works on any record",
      description:
        "The same control on a list row, in a record drawer and on a detail page, against one store — so a thing you starred from the explorer is here, rather than in an explorer-shaped list of its own.",
    },
    {
      target: "recents-table",
      title: "Visits, not the last thing you clicked",
      description:
        "The count is what separates a place you work from one you wandered into once. It is why this list stays useful after a month rather than being a record of the last ten minutes.",
    },
    {
      target: "capacity",
      title: "It has a ceiling, and says so",
      description:
        "Recents are capped and the oldest fall off. Said plainly rather than silently, because a list that quietly forgets is one somebody relies on for exactly as long as it takes to matter.",
    },
  ],

  "/settings/security": [
    {
      title: "Where you are signed in, and what happened",
      description:
        "Sessions and sign-ins are yours, not an administrator's report about you. Somebody has to be able to see their own account's history without asking, or nobody checks it at all.",
    },
    {
      target: "sessions-table",
      title: "Your current session is marked",
      description:
        "So that ending the others is a safe press. A list of six identical sessions with no way to tell which one you are using is a list nobody acts on.",
    },
    {
      target: "revoke-others",
      title: "Ending a session is immediate",
      description:
        "Not at the next token refresh. A revocation that takes fifteen minutes to apply is not a revocation you can use when you think somebody else is signed in.",
    },
    {
      target: "sign-ins-table",
      title: "Failures are here too",
      description:
        "A successful sign-in from somewhere unexpected and a run of failures from somewhere unexpected mean different things, and you need both to tell which one you are looking at.",
    },
  ],

  "/settings/preferences": [
    {
      title: "Yours, and they travel",
      description:
        "Stored against your account rather than in this browser, so signing in elsewhere brings them with you.",
    },
    {
      target: "pref-notifications",
      title: "How loudly the platform may interrupt",
      description:
        "Separate from whether a notification is *made* — “stop the pop-ups” must not also mean “stop telling me”. At most three appear at once; a burst collapses into one card.",
    },
    {
      target: "format-preview",
      title: "The effect, beside the control",
      description:
        "Every format prints a worked example in the shape you chose. A preference whose result you have to go and look for is one people set by trial.",
    },
  ],

  "/profile": [
    {
      title: "You, as the platform sees you",
      description:
        "The page that answers “why can I not export?” without an administrator: your role, your groups, and which permission came from which.",
    },
    {
      target: "edit-profile",
      title: "Correct your own details",
      description:
        "Your name, how to reach you, what you do and what clock you keep. Not your address or your role — the first proves who you are, the second is somebody else's decision about you.",
    },
    {
      target: "profile-stats",
      title: "Every number opens its rows",
      description:
        "“18 tasks in hand” that cannot be pressed is a number nobody can check — so each of these opens exactly the rows it counted, with the same filter that produced it.",
    },
  ],
};
