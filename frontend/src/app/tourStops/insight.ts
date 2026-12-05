/** Tours of the pages that answer questions with numbers: dashboards, analytics, reports and the report builder, the chart builder, maps, alerts and the explorer. */

import type { TourStop } from "@/app/tours";

export const insightTours: Record<string, TourStop[]> = {
  "/alerts": [
    {
      title: "Hear about the unusual, not the usual",
      description:
        "A watch judges each new point of a metric against its own recent history — or against the same slot in earlier weeks — and only speaks up when it is statistically out of line, spikes or drops.",
    },
    {
      target: "watch-grid",
      title: "Each card is a live metric",
      description:
        "The line is the recent series and the badge is the last verdict; open one to see the expected band, every flagged point and the exact window it was judged against.",
    },
    {
      target: "watch-new",
      title: "Preview before you commit",
      description:
        "The editor draws what the detector would have flagged over the last thirty buckets with your settings, so sensitivity is chosen by looking at the picture rather than by guessing a number.",
    },
  ],
  "/explore": [
    {
      title: "Ask the data anything",
      description:
        "Every dataset your role can read, queried through one endpoint. What you can filter, sort and group by comes from the server's own field catalogue — so this page can never offer a column the query would reject.",
    },
    {
      target: "view-mode",
      title: "Four ways to read one answer",
      description:
        "The same rows as a table, a list, cards or grouped. A table is for finding one record; the scanning modes are for reading down a set, and they load more rather than paging because a page boundary interrupts a read that had no reason to stop.",
    },
    {
      target: "explorer-settling",
      title: "It tells you when it is thinking",
      description:
        "The numbers on screen answer the last question that finished. While a new one is in flight the page says so, rather than showing a stale count as though it were the answer.",
    },
    {
      target: "bulk-bar",
      title: "Act on what you found",
      description:
        "Tick rows and the bar appears with the count on it. “Select everything matching” sends the *question*, not a list of ids — which is what lets it cover four hundred rows you have not scrolled to.",
    },
  ],

  "/dashboard": [
    {
      title: "The organisation's numbers, not yours",
      description:
        "Everything on this page is measured over a period and against the one before it of equal length, computed on the server. A dashboard that compared a full month with a part-month would be a page of arrows pointing the wrong way every first of the month.",
    },
    {
      target: "dashboard-alerts",
      title: "Only what is actually wrong",
      description:
        "The strip is absent when nothing needs attention — a permanent band reading “All good” is a band the eye stops seeing, and then the day it says something else it is invisible too. Each tag opens the rows behind it.",
    },
    {
      target: "dashboard-kpis",
      title: "A number nobody can act on is decoration",
      description:
        "Every tile carries its movement against the previous period and knows whether up is good: a rising backlog and rising revenue are not the same colour. Pressing one opens the records it counted, filtered to the same period.",
    },
    {
      target: "dashboard-charts",
      title: "Sized by what each one needs",
      description:
        "Not a uniform grid. A twenty-four-column heatmap in a third of the width is unreadable and a gauge in two thirds is mostly whitespace, so each shape declares its own span. Clicking a bar drills into the rows it stands for, carrying where you came from.",
    },
    {
      target: "dashboard-activity",
      title: "Who did what, while you were away",
      description:
        "The same feed as /activity, cut to this page's period. It is here because a number that moved and no record of anybody moving it is the start of a long afternoon.",
    },
  ],

  "/analytics": [
    {
      title: "One question, asked properly",
      description:
        "Group any dataset your role can read by any column it declares, and measure it however the catalogue allows. The same endpoint answers the chart builder, the report builder and the map — so the four screens cannot disagree about what a grouping means.",
    },
    {
      target: "analysis-scope",
      title: "The period is part of the question",
      description:
        "Named periods rather than two dates: “last 30 days” typed into two boxes on four screens is four slightly different answers by the end of the quarter. The server resolves the name, and every screen resolves it the same way.",
    },
    {
      target: "analysis-headline",
      title: "The answer, written as a sentence",
      description:
        "Built from the objects the SQL was built from, not from the controls you pressed — so it says what was actually asked. If the sentence surprises you, the query surprised you, and that is worth knowing before the number is quoted.",
    },
    {
      target: "analysis-matched",
      title: "What was matched, and what was drawn",
      description:
        "A chart of the top ten is not a chart of everything. The count says how many rows the question matched, and a collapsed tail is drawn as its own slice rather than dropped — a pie whose parts do not add to the total is a pie somebody reconciles twice.",
    },
  ],

  "/reports": [
    {
      title: "Questions somebody kept",
      description:
        "A report is a saved question, not a saved answer: opening one runs it again. That is why a report from March and the same report today are one definition over two months of data rather than two documents.",
    },
    {
      target: "reports",
      title: "Yours, and what has been shared with you",
      description:
        "Sharing a report shares the question. Every run still happens under the reader's own permissions, so a colleague who cannot read orders opens your orders report and is told so — rather than being handed rows they may not see.",
    },
    {
      target: "report-matched",
      title: "It says when it last ran, and how often",
      description:
        "A report nobody has run in a year is a definition nobody has checked against reality in a year. The run count is what separates the ones the team lives on from the ones somebody made once.",
    },
    {
      target: "run-report",
      title: "Run here, composed elsewhere",
      description:
        "This page answers; the chart builder composes the picture and the report builder puts several answers on a page with prose between them. Three screens because they are three jobs, and the question object is the same in all of them.",
    },
  ],

  "/charts/builder": [
    {
      title: "Picture-first, which is the half the report builder is not",
      description:
        "Here the question exists to make one picture as good as it can be. On /reports/builder a picture is one block on a page. Same compiler underneath, opposite centre of gravity.",
    },
    {
      target: "chart-question",
      title: "The question, in four parts",
      description:
        "Which rows, grouped how, measured how, over what period. Every option comes from the server's field catalogue, so this form cannot compose a question the query would reject.",
    },
    {
      target: "chart-preview",
      title: "Only the shapes the question can feed",
      description:
        "A line of categories implies an order the categories do not have, and a pie of months is a pie of months. Kinds that cannot read the current question are not offered — with the reason on hover — rather than offered and silently ignored.",
    },
    {
      target: "chart-themes",
      title: "Colour is not chosen here",
      description:
        "A palette per chart is how eighty screens end up with eighty greys. These are the platform's own scales, and the one thing that does carry meaning — status, severity, health — keeps its colour wherever it is drawn.",
    },
    {
      target: "open-save-chart",
      title: "Saving makes it available everywhere",
      description:
        "A saved chart is a report: it can go on a dashboard as a widget, into a document as a block, or be run on its own. That is why this screen has no export of its own — the answer belongs to the platform rather than to the page.",
    },
  ],

  "/maps": [
    {
      title: "The same analysis, on a ground",
      description:
        "Not a separate dataset. Anything with a place on it can be grouped and drawn here through the one analysis endpoint, which is why the totals here match the totals on a table of the same question.",
    },
    {
      target: "map-controls",
      title: "What is being measured, and where",
      description:
        "The dataset, the measure and the period are the question; the projection and the clustering are how it is drawn. Keeping them apart is what lets you change the picture without changing the answer.",
    },
    {
      target: "map-cities",
      title: "Clustered because a thousand pins is a blob",
      description:
        "Points that overlap at this zoom are drawn as one marker carrying its count. Zooming in splits them — the cluster is a rendering decision, not a filter, so nothing is hidden by it.",
    },
    {
      target: "map-coverage",
      title: "It says what it could not place",
      description:
        "Rows with no usable location are counted and named rather than quietly dropped. A map that showed nine hundred of a thousand records without saying so is a map somebody makes a decision from.",
    },
  ],

  "/dashboards": [
    {
      title: "Layouts you compose",
      description:
        "Not the fixed dashboard — this is one you build for the job you actually do, and share the way you share a saved search.",
    },
    {
      target: "toggle-edit",
      title: "Editing is a mode, not a page",
      description:
        "A builder on its own screen is a builder whose result you cannot see. Turn this on and the same page gains handles: drag a card by its heading, drag a corner to resize, or use the arrow keys.",
    },
    {
      target: "add-widget",
      title: "The widget is drawn beside the choice",
      description:
        "Adding one opens the real card next to the form, filled with live data — so what you preview is what lands on the grid.",
    },
    {
      target: "auto-arrange",
      title: "Two arrangers, two questions",
      description:
        "“Tidy up” closes the gaps and leaves everything where it is. “Auto-arrange” also packs the rows and gives the leftover width back, so the result reads as full rather than ragged.",
    },
    {
      target: "board-share",
      title: "Sharing is not sharing data",
      description:
        "Somebody you share with sees your layout, and every widget still answers under *their* permissions. A colleague who cannot read orders sees the card say so.",
    },
  ],

  "/reports/builder": [
    {
      title: "A document, not a chart",
      description:
        "The chart builder composes a *question*. This composes a *page*: a cover, headings, your own words, and the answers to several questions between them — exported as a real PDF or Word file.",
    },
    {
      target: "add-block",
      title: "Blocks",
      description:
        "A heading, a paragraph, a saved report's chart, rows from a dataset, a dataset's headline numbers. A block *names* a question rather than copying one, so the same document exported in June is June's data.",
    },
    {
      target: "document-paper",
      title: "The paper is the preview",
      description:
        "What you see is the document — same components, same endpoints the server resolves each block through when it writes the file.",
    },
    {
      target: "export-pdf",
      title: "The charts come from here",
      description:
        "There is no chart engine on the server. Your browser hands over the picture it has already drawn, so the file carries exactly what was on screen.",
    },
  ],
};
