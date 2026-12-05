/** Tours of the administration pages that keep the platform running: jobs, logs, audit, API clients, integrations, data quality, health, feature flags, SLA targets, maintenance and forms. */

import type { TourStop } from "@/app/tours";

export const operationsTours: Record<string, TourStop[]> = {
  "/admin/sla": [
    { title: "What a ticket is promised", description: "The first active policy that matches a ticket sets its clock. Saving any policy recomputes every ticket's deadline." },
    { target: "sla-policy", title: "Targets in business hours", description: "Per priority: when it must be answered and when resolved, counted in the policy's calendar — with pauses while waiting on the customer." },
    { target: "sla-new", title: "Add a policy", description: "Put the narrow ones first: a policy for one strategic customer above the catch-all." },
  ],
  "/admin/maintenance": [
    { title: "The page nobody sees on purpose", description: "What people get while the API is down or being deployed — previewed here with the outage simulated, so it can be checked without taking anything down." },
    { target: "maintenance-preview", title: "The real page, framed", description: "The same component the boot screen draws. It pings on a backoff and reloads by itself when the API answers." },
    { target: "maintenance-api-up", title: "Bring the API back", description: "Flip it to watch the recovery: the next ping succeeds, and the page reloads once — exactly as a reader would see it." },
  ],
  "/admin/forms": [
    { title: "Forms that become records", description: "Public or internal intake forms. Each answer is kept, and becomes a ticket, task or customer through the same rules a person's edit does." },
    { target: "form-row", title: "How each one is doing", description: "Answers this week, and the ones that did not become records — kept with the reason, ready to retry." },
    { target: "forms-new", title: "Design one", description: "Drag fields in, map each onto the record it creates, publish — and share the address." },
  ],

  "/admin/jobs": [
    {
      title: "What the platform is doing in the background",
      description:
        "Exports, imports, scheduled reports and maintenance all run as jobs on the same queue, so there is one place to answer “is it stuck” rather than one per feature.",
    },
    {
      target: "job-statuses",
      title: "Every status is reachable",
      description:
        "Queued, running, succeeded, failed and cancelled. A filter offering a state the system never produces is a filter that teaches somebody the system has states it does not.",
    },
    {
      target: "jobs-table",
      title: "A failure carries its reason",
      description:
        "The payload it ran with and the error it raised, together. A job list that says “failed” and nothing else is a list somebody has to read the server logs alongside.",
    },
  ],

  "/admin/logs": [
    {
      title: "The application's own log, readable",
      description:
        "Structured rather than a wall of text, so a line can be filtered by level, followed by its trace id, and opened next to the lines around it.",
    },
    {
      target: "log-levels",
      title: "Level is a filter, not a colour",
      description:
        "Warnings and errors are what this page is opened for. Being able to ask for them rather than scan for them is the difference between a log viewer and a text file.",
    },
    {
      target: "toggle-live",
      title: "Live, when you are watching something",
      description:
        "Off by default: a list that scrolls while you are reading it is one you cannot read. Turning it on says so plainly, and turning it off leaves you where you were.",
    },
    {
      target: "line-trace",
      title: "One request, end to end",
      description:
        "Every line carries the correlation id of the request that produced it, so a failure and the twelve lines that led to it can be pulled out of a busy log as one thread.",
    },
  ],

  "/admin/audit": [
    {
      title: "Who did what, kept separately",
      description:
        "Not the activity feed and not the log. An audit entry records a decision somebody made and cannot be edited or removed from this screen — a trail that can be tidied is not a trail.",
    },
    {
      target: "audit-total",
      title: "The count is over what you asked for",
      description:
        "Computed on the server over the whole filtered set, because “how many times did this happen” is the question audits are opened with.",
    },
    {
      target: "impersonated",
      title: "Acting as somebody else is marked",
      description:
        "An action taken while impersonating records both people. Recording only the impersonated account would make support indistinguishable from the user, which is the one thing an audit trail must never allow.",
    },
  ],

  "/admin/api": [
    {
      title: "Machines that talk to this platform",
      description:
        "A client is an identity with scopes, not a shared password. That is what makes it possible to say what a given integration did and to stop it without changing anything a person uses.",
    },
    {
      target: "clients-table",
      title: "Traffic is on the client",
      description:
        "Requests and errors, so a client that stopped working and a client nobody uses are distinguishable. Without it, retiring one is a guess.",
    },
    {
      target: "client-scopes",
      title: "Scopes are the platform's permissions",
      description:
        "The same catalogue roles are built from, so a client can never be granted something nothing checks — and reading what an integration may do needs no second vocabulary.",
    },
    {
      target: "client-keys",
      title: "A secret is shown once",
      description:
        "Stored hashed, so it cannot be shown again. Rotating adds a second live key before the first is removed, which is what lets a running integration be re-keyed without an outage.",
    },
  ],

  "/admin/integrations": [
    {
      title: "The outside services this depends on",
      description:
        "Each one says what it is for, whether it is reachable, and what stops working without it. A dependency whose absence is a mystery is a dependency nobody can plan around.",
    },
    {
      target: "integrations-table",
      title: "Checked, not assumed",
      description:
        "The state comes from an actual call rather than from whether configuration exists. Configured and working are different things, and the gap between them is where an outage lives.",
    },
    {
      target: "int-settings",
      title: "Credentials are write-only here",
      description:
        "Shown redacted and never returned by the API. A settings screen that renders a secret back into a text box is a secret in everybody's browser history.",
    },
  ],

  "/admin/quality": [
    {
      title: "Whether the data means what it claims",
      description:
        "Rules run against each dataset — required fields, references that resolve, values inside their declared vocabulary — so a broken assumption is found here rather than in a report six weeks later.",
    },
    {
      target: "quality-datasets",
      title: "Per dataset, because the answer is",
      description:
        "One overall percentage hides the dataset that is entirely broken behind five that are fine. Each is scored on its own and the worst is not averaged away.",
    },
    {
      target: "quality-findings",
      title: "A finding names its records",
      description:
        "With a link to exactly those rows in the explorer. A quality report that says “forty-one problems” and cannot show you the forty-one is a report nobody can act on.",
    },
  ],

  "/admin/health": [
    {
      title: "Now, and earlier",
      description:
        "The top half is what a deploy pipeline asks: is it working. The bottom half is what a person usually wants — was it working at four o'clock, when the thing they are investigating happened.",
    },
    {
      target: "health-history",
      title: "An outage is a period",
      description:
        "Consecutive unhealthy readings collapse into one incident, so a three-hour outage is not listed as three. Latency is the line; status is the band under it.",
    },
    {
      target: "health-range",
      title: "Any window you like",
      description:
        "Eight hours to thirty days, or an exact range. Long windows are bucketed by taking the *worst* status in each bucket — averaging would round an outage away.",
    },
  ],

  "/admin/flags": [
    {
      title: "Switches that are wired to something",
      description:
        "A flag here changes the platform for the people it names: a feature that is off is not in the navigation and its address is refused, said as “switched off” rather than as a permission refusal.",
    },
    {
      target: "flags-table",
      title: "On for whom",
      description:
        "A rollout is a stable hash of the flag and the person, never a fresh draw — so a feature cannot flicker on and off between requests and leave a bug nobody can reproduce.",
    },
  ],
};
