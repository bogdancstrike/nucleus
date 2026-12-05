/**
 * Time & decisions, mocked with in-memory state: a timer that starts and
 * stops, a week whose cells and submission change it, an approvals queue that
 * decisions shrink, SLA policies and calendars, and intake forms with
 * submissions. `resetDecisions()` puts everything back between tests.
 */

import { timeApprovalHandlers } from "./decisionsTimeRoutes";
import { slaFormHandlers } from "./decisionsSlaRoutes";

export const decisionHandlers = [
  ...timeApprovalHandlers,
  ...slaFormHandlers,
];

export { decisionCalls, resetDecisions } from "./decisionsFixtures";
