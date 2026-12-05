/**
 * Records & analytics (§12, §13, §17, §18, §22, §25), mocked in memory so a
 * test can drag a contract, restore a version, paste into the grid, fire an
 * anomaly and unlock a public dashboard and see the result come back.
 * `resetRecordsAnalytics()` puts the fixtures back; tests call it in `beforeEach`.
 */

import { healthContractHandlers } from "./recordsAnalyticsHealthRoutes";
import { versionAlertHandlers } from "./recordsAnalyticsAlertRoutes";

export const recordsAnalyticsHandlers = [
  ...healthContractHandlers,
  ...versionAlertHandlers,
];

export { contract, watch, anomaly, ra, resetRecordsAnalytics } from "./recordsAnalyticsFixtures";
