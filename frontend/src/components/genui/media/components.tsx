/**
 * Pictures and places for the assistant's generative UI: `Places` (cards with
 * a photo, plus a map of all of them), `Map` (pins only) and `Gallery`
 * (pictures of named things). Photos come from Wikipedia by article title
 * (`wiki.ts`), never from a URL the model made up.
 */
import { defineComponent } from "@openuidev/react-lang";
import { z } from "zod/v4";

import { PlaceMap } from "@/components/insights/nodes/PlaceMap";
import { useWiki } from "./wiki";

const place = z.object({
  name: z.string(),
  lat: z.number().describe("latitude in degrees"),
  lon: z.number().describe("longitude in degrees"),
  description: z.string().optional(),
  wiki: z.string().optional().describe("exact English Wikipedia article title, for the photo"),
});

function Photo({ wiki, alt }: { wiki?: string; alt: string }) {
  const summary = useWiki(wiki);
  if (summary === undefined) return <div className="nx-genui-photo is-loading" aria-hidden="true" />;
  if (!summary?.image) return <div className="nx-genui-photo is-empty" aria-hidden="true" />;
  return (
    <a className="nx-genui-photo" href={summary.url} target="_blank" rel="noreferrer noopener" title={`${summary.title} — Wikipedia`}>
      <img src={summary.image} alt={alt} loading="lazy" referrerPolicy="no-referrer" data-testid="genui-photo" />
    </a>
  );
}

export const mediaComponents = [
  defineComponent({
    name: "Places",
    description: "Places to visit or locations to compare: a card with a photo per place, then a map with every place pinned.",
    props: z.object({ title: z.string(), places: z.array(place) }),
    component: ({ props }) => (
      <div className="nx-genui-places nx-in-card" data-testid="genui-places">
        <div className="nx-in-title">{props.title}</div>
        <div className="nx-genui-place-grid">
          {props.places.slice(0, 8).map((p, i) => (
            <article key={`${p.name}-${i}`} className="nx-genui-place">
              <Photo wiki={p.wiki ?? p.name} alt={p.name} />
              <div className="nx-genui-place-body">
                <span className="nx-genui-place-n">{i + 1}</span>
                <strong>{p.name}</strong>
                {p.description && <p>{p.description}</p>}
              </div>
            </article>
          ))}
        </div>
        <PlaceMap pins={props.places.slice(0, 8)} />
      </div>
    ),
  }),
  defineComponent({
    name: "Map",
    description: "A map with pinned locations (no photos) — routes, offices, sites.",
    props: z.object({ title: z.string(), places: z.array(place) }),
    component: ({ props }) => (
      <div className="nx-in-card" data-testid="genui-map-card">
        <div className="nx-in-title">{props.title}</div>
        <PlaceMap pins={props.places.slice(0, 20)} height={320} />
      </div>
    ),
  }),
  defineComponent({
    name: "Gallery",
    description: "Pictures of named things (landmarks, animals, artworks, products), each by its Wikipedia article title.",
    props: z.object({ title: z.string(), items: z.array(z.object({ wiki: z.string(), caption: z.string().optional() })) }),
    component: ({ props }) => (
      <div className="nx-in-card" data-testid="genui-gallery">
        <div className="nx-in-title">{props.title}</div>
        <div className="nx-genui-gallery">
          {props.items.slice(0, 8).map((it, i) => (
            <figure key={`${it.wiki}-${i}`}>
              <Photo wiki={it.wiki} alt={it.caption ?? it.wiki} />
              <figcaption>{it.caption ?? it.wiki}</figcaption>
            </figure>
          ))}
        </div>
      </div>
    ),
  }),
];
