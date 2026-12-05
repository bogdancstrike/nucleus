/**
 * Places on a real map (Leaflet over OpenStreetMap tiles).
 *
 * Pins are numbered `divIcon`s in the accent colour — no marker images to
 * bundle — and the view fits every pin. Leaflet is imported when the map
 * mounts, so it only loads for an answer that draws one. Coordinates outside
 * the globe are dropped rather than drawn in the sea. Shared by the insight
 * `map` node and the assistant's generated `Places` / `Map`.
 *
 * With external media turned off (`ai.external_media`), no tile is fetched
 * from OpenStreetMap: the pins keep their places on a plain ground, and a note
 * says why there is no map under them.
 */
import { useEffect, useRef } from "react";

import { useExternalMedia } from "@/settings/externalMedia";

import "leaflet/dist/leaflet.css";
import "@/styles/genui.css";

export interface Pin {
  name: string;
  lat: number;
  lon: number;
  description?: string;
}

export const TILES = "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png";
export const ATTRIBUTION = '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors';

export function validPins(pins: Pin[]): Pin[] {
  return pins.filter((p) => Number.isFinite(p.lat) && Number.isFinite(p.lon) && Math.abs(p.lat) <= 90 && Math.abs(p.lon) <= 180);
}

function escape(text: string): string {
  return text.replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
}

export function PlaceMap({ pins, height = 280 }: { pins: Pin[]; height?: number }) {
  const box = useRef<HTMLDivElement>(null);
  const tiles = useExternalMedia();
  const points = validPins(pins);
  const key = JSON.stringify(points);

  useEffect(() => {
    const el = box.current;
    const shown = JSON.parse(key) as Pin[];
    if (!el || !shown.length) return;
    let map: import("leaflet").Map | undefined;
    let observer: ResizeObserver | undefined;
    let cancelled = false;
    void import("leaflet").then((L) => {
      if (cancelled) return;
      map = L.map(el, { scrollWheelZoom: false, attributionControl: tiles });
      if (tiles) L.tileLayer(TILES, { attribution: ATTRIBUTION, maxZoom: 18 }).addTo(map);
      const markers = shown.map((p, i) =>
        L.marker([p.lat, p.lon], {
          title: p.name,
          icon: L.divIcon({ className: "nx-genui-pin", html: `<span>${i + 1}</span>`, iconSize: [26, 26], iconAnchor: [13, 26] }),
        })
          .bindPopup(`<strong>${escape(p.name)}</strong>${p.description ? `<br/>${escape(p.description)}` : ""}`)
          .addTo(map!),
      );
      const [only] = shown;
      const fit = () => {
        if (!map) return;
        map.invalidateSize();
        if (markers.length === 1 && only) map.setView([only.lat, only.lon], 10);
        else map.fitBounds(L.latLngBounds(shown.map((p) => [p.lat, p.lon] as [number, number])), { padding: [28, 28] });
      };
      fit();
      // A map laid out before its card has a size (a grid still settling, a
      // tab not yet shown) draws no tiles and fits the wrong zoom: re-measure
      // whenever the box changes size.
      if (typeof ResizeObserver !== "undefined") {
        let last = `${el.clientWidth}x${el.clientHeight}`;
        observer = new ResizeObserver(() => {
          const now = `${el.clientWidth}x${el.clientHeight}`;
          if (now !== last && el.clientWidth > 0) {
            last = now;
            fit();
          }
        });
        observer.observe(el);
      }
    });
    return () => {
      cancelled = true;
      observer?.disconnect();
      map?.remove();
    };
  }, [key, tiles]);

  if (!points.length) return null;
  const map = (
    <div
      ref={box}
      className={`nx-genui-map${tiles ? "" : " is-offline"}`}
      style={{ height }}
      data-testid="genui-map"
      data-pins={points.length}
      data-tiles={tiles ? "osm" : "none"}
    />
  );
  if (tiles) return map;
  return (
    <figure className="nx-genui-map-offline">
      {map}
      <figcaption data-testid="genui-map-offline">
        Map tiles are turned off on this installation; the pins are placed by their coordinates.
      </figcaption>
    </figure>
  );
}
