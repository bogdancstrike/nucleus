import { render, screen, waitFor, within } from "@testing-library/react";
import { http, HttpResponse } from "msw";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";

import { server } from "@/test/server";
import { AppearanceProvider } from "@/theme/AppearanceProvider";

import { RichAnswer } from "../RichAnswer";
import { validPins } from "@/components/insights/nodes/PlaceMap";
import { clearWikiCache, safeImage, summaryUrl } from "./wiki";

const leaflet = vi.hoisted(() => {
  const map = { setView: vi.fn(), fitBounds: vi.fn(), remove: vi.fn(), invalidateSize: vi.fn() };
  const marker = { bindPopup: vi.fn(() => marker), addTo: vi.fn(() => marker) };
  return {
    map, marker,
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

afterEach(() => {
  clearWikiCache();
  vi.clearAllMocks();
});

function wiki() {
  server.use(
    http.get("https://en.wikipedia.org/api/rest_v1/page/summary/:title", ({ params }) =>
      params.title === "Nowhere_Land"
        ? new HttpResponse(null, { status: 404 })
        : HttpResponse.json({
            title: String(params.title).replace(/_/g, " "),
            thumbnail: { source: `https://upload.wikimedia.org/${String(params.title)}.jpg` },
            content_urls: { desktop: { page: `https://en.wikipedia.org/wiki/${String(params.title)}` } },
          }),
    ),
  );
}

function draw(code: string) {
  render(
    <MemoryRouter>
      <AppearanceProvider>
        <RichAnswer text={"Here you go.\n```openui-lang\n" + code + "\n```"} />
      </AppearanceProvider>
    </MemoryRouter>,
  );
}

describe("places and pictures", () => {
  it("draws a card with a Wikipedia photo per place and pins them all on a map", async () => {
    wiki();
    draw(`root = Stack([p])
p = Places("Best of Romania", [{name: "Bran Castle", lat: 45.515, lon: 25.367, description: "Dracula's castle", wiki: "Bran Castle"}, {name: "Danube Delta", lat: 45.1, lon: 29.3}, {name: "Nowhere", lat: 46, lon: 24, wiki: "Nowhere Land"}])`);
    const card = await screen.findByTestId("genui-places");
    expect(within(card).getByText("Best of Romania")).toBeInTheDocument();
    expect(within(card).getByText("Dracula's castle")).toBeInTheDocument();
    await waitFor(() => expect(within(card).getAllByTestId("genui-photo")).toHaveLength(2));
    expect(within(card).getAllByTestId("genui-photo")[0]).toHaveAttribute("src", "https://upload.wikimedia.org/Bran_Castle.jpg");
    expect(card.querySelector(".nx-genui-photo.is-empty")).not.toBeNull(); // the article that does not exist
    expect(within(card).getByTestId("genui-map")).toHaveAttribute("data-pins", "3");
    await waitFor(() => expect(leaflet.L.marker).toHaveBeenCalledTimes(3));
    expect(leaflet.map.fitBounds).toHaveBeenCalled();
    expect(leaflet.marker.bindPopup).toHaveBeenCalledWith("<strong>Bran Castle</strong><br/>Dracula&#39;s castle");
  });

  it("centres a single pin and drops coordinates off the globe", async () => {
    draw(`root = Stack([m])
m = Map("Office", [{name: "HQ", lat: 44.43, lon: 26.1}, {name: "Bad", lat: 200, lon: 0}])`);
    const map = await screen.findByTestId("genui-map");
    expect(map).toHaveAttribute("data-pins", "1");
    await waitFor(() => expect(leaflet.map.setView).toHaveBeenCalledWith([44.43, 26.1], 10));
    expect(validPins([{ name: "x", lat: Number.NaN, lon: 0 }])).toEqual([]);
  });

  it("shows a gallery of named things", async () => {
    wiki();
    draw(`root = Stack([g])
g = Gallery("Wildlife", [{wiki: "Brown bear", caption: "Bear"}, {wiki: "Lynx"}])`);
    const gallery = await screen.findByTestId("genui-gallery");
    expect(within(gallery).getByText("Bear")).toBeInTheDocument();
    expect(within(gallery).getByText("Lynx")).toBeInTheDocument();
    await waitFor(() => expect(within(gallery).getAllByTestId("genui-photo")).toHaveLength(2));
  });

  it("only accepts https Wikimedia images and builds safe summary URLs", () => {
    expect(safeImage("https://upload.wikimedia.org/a.jpg")).toBeTruthy();
    expect(safeImage("http://upload.wikimedia.org/a.jpg")).toBeUndefined();
    expect(safeImage("https://evil.example/a.jpg")).toBeUndefined();
    expect(safeImage("not a url")).toBeUndefined();
    expect(safeImage(3)).toBeUndefined();
    expect(safeImage("javascript:alert(1)")).toBeUndefined();
    expect(safeImage("https://en.wikipedia.org/wiki/Bran_Castle")).toBeTruthy();
    expect(summaryUrl("Bran Castle", "ro")).toBe("https://ro.wikipedia.org/api/rest_v1/page/summary/Bran_Castle");
    expect(summaryUrl("a/b", "javascript:")).toBe("https://en.wikipedia.org/api/rest_v1/page/summary/a%2Fb");
  });
});
