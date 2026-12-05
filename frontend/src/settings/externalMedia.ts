/**
 * Whether answers may load media from outside the installation (§ admin
 * setting `ai.external_media`): OpenStreetMap tiles under a map, Wikipedia
 * photos on a card.
 *
 * An installation without internet access — or one whose policy forbids
 * calling third parties from a reader's browser — turns it off; the map then
 * draws its pins on a plain ground and the cards keep their words. The value
 * comes from `/meta/app` (`features.external_media`) at start-up and changes
 * when an administrator saves the setting. It lives in a small store rather
 * than a query so the map and the photo loader — which also render in the
 * showcase, in tests and in previews without a query client — can read it.
 */
import { useSyncExternalStore } from "react";

export const EXTERNAL_MEDIA_SETTING = "ai.external_media";

let allowed = true;
const listeners = new Set<() => void>();

/** Allow or forbid external media; `undefined` (an older server) means allowed. */
export function setExternalMedia(value: boolean | undefined): void {
  const next = value !== false;
  if (next === allowed) return;
  allowed = next;
  // For the stylesheet: photo slots are hidden rather than left as empty boxes.
  if (typeof document !== "undefined") {
    if (next) delete document.documentElement.dataset["externalMedia"];
    else document.documentElement.dataset["externalMedia"] = "off";
  }
  listeners.forEach((listener) => listener());
}

export function externalMediaAllowed(): boolean {
  return allowed;
}

/** Follow an administrator's save of the setting, whichever page made it. */
export function noteSettingSaved(setting: { key: string; value: unknown }): void {
  if (setting.key === EXTERNAL_MEDIA_SETTING) setExternalMedia(setting.value !== false);
}

function subscribe(listener: () => void): () => void {
  listeners.add(listener);
  return () => listeners.delete(listener);
}

export function useExternalMedia(): boolean {
  return useSyncExternalStore(subscribe, externalMediaAllowed, externalMediaAllowed);
}
