import { act, render, screen, waitFor, within } from "@testing-library/react";
import { http, HttpResponse } from "msw";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";

import { RichAnswer } from "@/components/genui/RichAnswer";
import { clearWikiCache, fetchSummary } from "@/components/genui/media/wiki";
import { PlaceMap } from "@/components/insights/nodes/PlaceMap";
import { server } from "@/test/server";
import { AppearanceProvider } from "@/theme/AppearanceProvider";

import { externalMediaAllowed, noteSettingSaved, setExternalMedia } from "./externalMedia";

const leaflet = vi.hoisted(() => {
  const map = { setView: vi.fn(), fitBounds: vi.fn(), remove: vi.fn(), invalidateSize: vi.fn() };
  const marker = { bindPopup: vi.fn(() => marker), addTo: vi.fn(() => marker) };
  return {
    map,
    L: {
      map: vi.fn(() => map),
      tileLayer: vi.fn(() => ({ addTo: vi.fn() })),
      marker: vi.fn(() => marker),
      divIcon: vi.fn((o: unknown) => o),
      latLngBounds: vi.fn((b: unknown) => b),
    },
  };
});
vi.mock("leaflet", () => ({ default: leaflet.L, ...leaflet.L }));
vi.mock("leaflet/dist/leaflet.css", () => ({}));

/** Counts every request to Wikipedia, and answers each with a photo. */
function wikipedia() {
  const asked: string[] = [];
  server.use(
    http.get("https://en.wikipedia.org/api/rest_v1/page/summary/:title", ({ params }) => {
      asked.push(String(params.title));
      return HttpResponse.json({
        title: String(params.title),
        thumbnail: { source: `https://upload.wikimedia.org/${String(params.title)}.jpg` },
      });
    }),
  );
  return asked;
}

const PINS = [{ name: "Bran Castle", lat: 45.515, lon: 25.367 }, { name: "Sibiu", lat: 45.79, lon: 24.15 }];

afterEach(() => {
  setExternalMedia(true);
  clearWikiCache();
  vi.clearAllMocks();
});

/**
 * The offline media switch (`ai.external_media`): an installation that may not
 * reach third parties from a reader's browser gets pins without tiles and
 * cards without photos — and not one request to OpenStreetMap or Wikipedia.
 */
describe("external media", () => {
  it("is allowed unless the server says otherwise, and follows an administrator's save", () => {
    setExternalMedia(undefined);
    expect(externalMediaAllowed()).toBe(true);
    noteSettingSaved({ key: "ai.external_media", value: false });
    expect(externalMediaAllowed()).toBe(false);
    expect(document.documentElement.dataset["externalMedia"]).toBe("off");
    noteSettingSaved({ key: "something.else", value: true });
    expect(externalMediaAllowed()).toBe(false);
    noteSettingSaved({ key: "ai.external_media", value: true });
    expect(externalMediaAllowed()).toBe(true);
    expect(document.documentElement.dataset["externalMedia"]).toBeUndefined();
  });

  it("draws the map over OpenStreetMap tiles when allowed", async () => {
    render(<PlaceMap pins={PINS} />);
    expect(await screen.findByTestId("genui-map")).toHaveAttribute("data-tiles", "osm");
    await waitFor(() => expect(leaflet.L.tileLayer).toHaveBeenCalledTimes(1));
    expect(screen.queryByTestId("genui-map-offline")).not.toBeInTheDocument();
  });

  it("pins the places on a plain ground, with a note, and loads no tile when turned off", async () => {
    setExternalMedia(false);
    render(<PlaceMap pins={PINS} />);
    expect(await screen.findByTestId("genui-map")).toHaveAttribute("data-tiles", "none");
    expect(screen.getByTestId("genui-map-offline")).toHaveTextContent("Map tiles are turned off");
    await waitFor(() => expect(leaflet.L.marker).toHaveBeenCalledTimes(2));
    expect(leaflet.L.tileLayer).not.toHaveBeenCalled();
    expect(leaflet.L.map).toHaveBeenCalledWith(expect.anything(), expect.objectContaining({ attributionControl: false }));
  });

  it("fetches no Wikipedia photo when turned off, and the cards keep their words", async () => {
    const asked = wikipedia();
    setExternalMedia(false);
    expect(await fetchSummary("Bran Castle")).toBeNull();
    render(
      <MemoryRouter>
        <AppearanceProvider>
          <RichAnswer
            text={'Two stops.\n```openui-lang\nroot = Stack([p])\np = Places("Transylvania", [{name: "Bran Castle", lat: 45.515, lon: 25.367, description: "A castle on a rock", wiki: "Bran Castle"}])\n```'}
          />
        </AppearanceProvider>
      </MemoryRouter>,
    );
    const card = await screen.findByTestId("genui-places");
    expect(within(card).getByText("Bran Castle")).toBeInTheDocument();
    expect(within(card).getByText("A castle on a rock")).toBeInTheDocument();
    await waitFor(() => expect(card.querySelector(".nx-genui-photo.is-empty")).not.toBeNull());
    expect(within(card).queryByTestId("genui-photo")).not.toBeInTheDocument();
    expect(asked).toEqual([]);
  });

  it("loads the photos again once an administrator turns it back on", async () => {
    const asked = wikipedia();
    setExternalMedia(false);
    render(
      <MemoryRouter>
        <AppearanceProvider>
          <RichAnswer text={'```openui-lang\nroot = Stack([g])\ng = Gallery("Sights", [{wiki: "Bran Castle"}])\n```'} />
        </AppearanceProvider>
      </MemoryRouter>,
    );
    await screen.findByTestId("genui-gallery");
    expect(asked).toEqual([]);
    act(() => setExternalMedia(true));
    expect(await screen.findByTestId("genui-photo")).toHaveAttribute("src", "https://upload.wikimedia.org/Bran_Castle.jpg");
  });
});
