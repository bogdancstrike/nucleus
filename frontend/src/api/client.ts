/**
 * The HTTP client every request goes through.
 *
 * Three things it guarantees, so that no caller has to:
 *
 * 1. **A correlation id on every request**, echoed back by the server and
 *    attached to any error. A screenshot of a failure that carries the id is
 *    a failure somebody can find in the logs; one without it is a support
 *    ticket that starts with "when did this happen?".
 * 2. **Domain errors as `ApiError`.** The backend answers every failure with
 *    `{error, message, details?}`. Turning that into one exception type means
 *    a screen can ask "was this a 403, and which permission was missing?"
 *    rather than parsing bodies itself.
 * 3. **Cancellation.** Every call accepts a signal, because a filter that
 *    fires on each keystroke will otherwise render the answer to a question
 *    the user has already stopped asking.
 */

export {
  type ApiErrorBody,
  ApiError,
  type RequestOptions,
  setFeatureDisabledHandler,
  setTokenProvider,
  accessToken,
  setImpersonation,
  getImpersonation,
} from "./http/session";
export {
  lastFailedCorrelationId,
  setUnauthorizedHandler,
  buildQuery,
  request,
  download,
  filenameFrom,
  api,
} from "./http/request";
