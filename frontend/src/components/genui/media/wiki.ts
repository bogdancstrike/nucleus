/**
 * A picture for a named thing, from Wikipedia — so the model never has to
 * invent an image URL (it cannot know one that exists). It names an article;
 * the page's summary gives its lead image and a one-line extract. Answers are
 * cached for the session, and a miss is simply no picture.
 *
 * With external media turned off (`ai.external_media`) nothing is fetched:
 * every title answers "no picture", and the card keeps its words.
 */
import { useEffect, useState } from "react";

import { externalMediaAllowed, useExternalMedia } from "@/settings/externalMedia";

export interface WikiSummary {
  title: string;
  image?: string;
  extract?: string;
  url?: string;
}

const cache = new Map<string, Promise<WikiSummary | null>>();

/** The summary endpoint; `lang` is a Wikipedia language code (en, ro, …). */
export function summaryUrl(title: string, lang = "en"): string {
  const safeLang = /^[a-z]{2,3}$/.test(lang) ? lang : "en";
  return `https://${safeLang}.wikipedia.org/api/rest_v1/page/summary/${encodeURIComponent(title.trim().replace(/ /g, "_"))}`;
}

export function fetchSummary(title: string, lang = "en"): Promise<WikiSummary | null> {
  if (!externalMediaAllowed()) return Promise.resolve(null);
  const key = `${lang}:${title}`;
  let hit = cache.get(key);
  if (!hit) {
    hit = fetch(summaryUrl(title, lang), { credentials: "omit", referrerPolicy: "no-referrer" })
      .then((r) => (r.ok ? (r.json() as Promise<Record<string, unknown>>) : null))
      .then((body) => {
        if (!body) return null;
        const thumb = (body.originalimage ?? body.thumbnail) as { source?: string } | undefined;
        const urls = body.content_urls as { desktop?: { page?: string } } | undefined;
        return {
          title: typeof body.title === "string" ? body.title : title,
          image: safeImage(thumb?.source),
          extract: typeof body.extract === "string" ? body.extract : undefined,
          url: safeImage(urls?.desktop?.page),
        };
      })
      .catch(() => null);
    cache.set(key, hit);
  }
  return hit;
}

/** Only https, on Wikimedia or Wikipedia — for the image, and for the page the photo links to. */
export function safeImage(src: unknown): string | undefined {
  if (typeof src !== "string") return undefined;
  try {
    const url = new URL(src);
    return url.protocol === "https:" && /(^|\.)wikimedia\.org$|(^|\.)wikipedia\.org$/.test(url.hostname) ? src : undefined;
  } catch {
    return undefined;
  }
}

export function useWiki(title: string | undefined, lang?: string): WikiSummary | null | undefined {
  const [state, setState] = useState<WikiSummary | null | undefined>(undefined);
  const allowed = useExternalMedia();
  useEffect(() => {
    if (!title || !allowed) return setState(null);
    let live = true;
    setState(undefined);
    void fetchSummary(title, lang).then((s) => live && setState(s));
    return () => {
      live = false;
    };
  }, [title, lang, allowed]);
  return state;
}

/** For tests. */
export function clearWikiCache(): void {
  cache.clear();
}
