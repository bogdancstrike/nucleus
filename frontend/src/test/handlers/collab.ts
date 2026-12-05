/**
 * Collaboration's API (§47–49), mocked with a little in-memory state: chat
 * channels whose messages are comments, presence, the wiki's spaces, pages,
 * history, links and meeting notes. `resetCollab()` restores the fixture.
 */

import { collabChatHandlers } from "./collabChatRoutes";
import { collabWikiHandlers } from "./collabWikiRoutes";

export const collabHandlers = [
  ...collabChatHandlers,
  ...collabWikiHandlers,
];

export { ME, MARA, OTTO, collabCalls, resetCollab } from "./collabFixtures";
