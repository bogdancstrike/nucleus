# `src/test/handlers` — Mocked API by area

The MSW handlers for the larger areas, each with a little in-memory state so a test can write and read back; `src/test/handlers.ts` combines them with the rest.

## Files

| File | What it is |
| --- | --- |
| `assistant.ts` | The assistant's API (§41–46), mocked with a little in-memory state so a test can create, rename, delete and talk to a conversation and see the history change |
| `assistantLibrary.ts` | The assistant's library — projects, saved prompts and the Data-mode tools — mocked with in-memory state a test can read back |
| `collab.ts` | Collaboration's API (§47–49), mocked with a little in-memory state: chat channels whose messages are comments, presence, the wiki's spaces, pages, history, links and meeting notes |
| `collabChatRoutes.ts` | Mocked API: chat channels and conversations |
| `collabFixtures.ts` | Chat channels and messages, and wiki spaces and pages, that the collaboration handlers serve and tests reset |
| `collabWikiRoutes.ts` | Mocked API: the wiki — spaces, pages and their history |
| `decisions.ts` | Time & decisions, mocked with in-memory state: a timer that starts and stops, a week whose cells and submission change it, an approvals queue that decisions shrink, SLA policies and calendars, and intake forms with… |
| `decisionsFixtures.ts` | Time entries, approvals, SLA targets and forms behind the decision handlers, with the call log tests read |
| `decisionsSlaRoutes.ts` | Mocked API: SLA targets and forms |
| `decisionsTimeRoutes.ts` | Mocked API: timesheets and approvals |
| `developers.ts` | The developer portal (§31), mocked: a two-group reference, usage, and captures |
| `flags.ts` | Feature-flag administration beyond the list (§27): preview-as and history |
| `insights.ts` | Insights (§43), mocked: a gallery, suggestions, drafts from a question or a suggestion, and the saved-insight actions — in memory so a test sees changes |
| `knowledge.ts` | Ask your documents (§44), mocked with in-memory collections, documents and answers so a test can create a collection, add files, ask and see citations |
| `onboarding.ts` | Onboarding (§38), mocked: an administrator's checklist and sample areas |
| `planning.ts` | Work planning (§18), mocked in memory: a timeline with a dependency chain, sprints with a backlog, templates, lane limits, and one task's plan — so a test can drag, link, plan, start, complete and see the result come… |
| `planningFixtures.ts` | Timeline bars, sprints and cards, and recurrence rules behind the planning handlers |
| `planningRoutes.ts` | Mocked API: timelines, sprints and recurrences |
| `recordsAnalytics.ts` | Records & analytics (§12, §13, §17, §18, §22, §25), mocked in memory so a test can drag a contract, restore a version, paste into the grid, fire an anomaly and unlock a public dashboard and see the result come back |
| `recordsAnalyticsAlertRoutes.ts` | Mocked API: version history, grid saves, alerts and public links |
| `recordsAnalyticsFixtures.ts` | Contracts, portfolio health, metric watches and anomalies, version history and public dashboards behind the records-analytics handlers |
| `recordsAnalyticsHealthRoutes.ts` | Mocked API: portfolio health and contracts |
| `workflows.ts` | The workflow canvas (§49), mocked: one branching workflow with a draft, versions, run counts, a sample record and a test trace |

## Folders

- [`src/test/handlers/api`](api/docs.md) — Mock API handlers by area

## Entry points and exports

- `assistant.ts` — `assistantState`, `resetAssistant`, `brief`, `filterSuggestion`, `assistantHandlers`, `meWithAi`
- `assistantLibrary.ts` — `libraryState`, `resetLibrary`, `LIBRARY_TOOLS`, `assistantLibraryHandlers`
- `collab.ts` — `collabHandlers`, `ME`, `MARA`, `OTTO`, `collabCalls`, `resetCollab`
- `collabChatRoutes.ts` — `collabChatHandlers`
- `collabFixtures.ts` — `NOW`, `ME`, `MARA`, `OTTO`, `people`, `channel`, `msg`, `channels`…
- `collabWikiRoutes.ts` — `collabWikiHandlers`
- `decisions.ts` — `decisionHandlers`, `decisionCalls`, `resetDecisions`
- `decisionsFixtures.ts` — `DAYS`, `at`, `timeEntry`, `approval`, `state`, `decisionCalls`, `resetDecisions`, `TARGETS`…
- `decisionsSlaRoutes.ts` — `slaFormHandlers`
- `decisionsTimeRoutes.ts` — `timeApprovalHandlers`
- `developers.ts` — `devState`, `resetDevelopers`, `developerHandlers`
- `flags.ts` — `flagHandlers`
- `insights.ts` — `BOUND_BLOCKS`, `insightsState`, `insightsFlags`, `resetInsights`, `insightsHandlers`
- `knowledge.ts` — `knowledgeDocument`, `knowledgeState`, `resetKnowledge`, `knowledgeFlags`, `knowledgeHandlers`
- `onboarding.ts` — `onboardingState`, `resetOnboarding`, `onboardingHandlers`
- `planning.ts` — `planningHandlers`, `bar`, `card`, `planningState`, `resetPlanning`
- `planningFixtures.ts` — `P`, `TODAY`, `bar`, `card`, `sprintOf`, `planningState`, `resetPlanning`, `detail`…
- `planningRoutes.ts` — `planningRouteHandlers`
- `recordsAnalytics.ts` — `recordsAnalyticsHandlers`, `contract`, `watch`, `anomaly`, `ra`, `resetRecordsAnalytics`
- `recordsAnalyticsAlertRoutes.ts` — `versionAlertHandlers`
- `recordsAnalyticsFixtures.ts` — `P`, `STAGES`, `LABEL`, `PROB`, `contract`, `entry`, `MODEL`, `watch`…
- `recordsAnalyticsHealthRoutes.ts` — `healthContractHandlers`
- `workflows.ts` — `canvasGraph`, `canvasState`, `resetCanvas`, `canvasCatalogueExtras`, `workflowHandlers`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/api/docs`](../../api/docs/docs.md), [`src/api/planning`](../../api/planning/docs.md), [`src/api/recordsAnalytics`](../../api/recordsAnalytics/docs.md), [`src/test`](../docs.md).

Part of [`src/test`](../docs.md).
