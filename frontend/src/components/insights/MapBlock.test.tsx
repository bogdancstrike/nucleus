import { render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { AppearanceProvider } from "@/theme/AppearanceProvider";

import { InsightView } from "./InsightView";
import { parseNode } from "./spec";

const leaflet = vi.hoisted(() => {
  const map = { setView: vi.fn(), fitBounds: vi.fn(), remove: vi.fn(), invalidateSize: vi.fn() };
  const marker = { bindPopup: vi.fn(() => marker), addTo: vi.fn(() => marker) };
  const L = { map: vi.fn(() => map), tileLayer: vi.fn(() => ({ addTo: vi.fn() })), marker: vi.fn(() => marker),
    divIcon: vi.fn((o: unknown) => o), latLngBounds: vi.fn((b: unknown) => b) };
  return { map, marker, L };
});
vi.mock("leaflet", () => ({ default: leaflet.L, ...leaflet.L }));
vi.mock("leaflet/dist/leaflet.css", () => ({}));
afterEach(() => vi.clearAllMocks());

const bound = {
  type: "map", title: "Revenue by city", format: "currency",
  data: { measure: "Revenue", unplaced: 4, points: [
    { name: "Bucharest", subtitle: "Romania", lat: 44.43, lon: 26.1, value: 120000 },
    { name: "Berlin", subtitle: "Germany", lat: 52.52, lon: 13.4, value: 80000 },
    { name: "Nowhere", lat: "x", lon: 1, value: 1 },
  ] },
};

describe("the insight map", () => {
  it("pins every placed city, ranks them beside the map and counts the unplaced", async () => {
    render(<AppearanceProvider><InsightView blocks={[bound]} /></AppearanceProvider>);
    const map = screen.getByTestId("insight-map");
    expect(within(map).getByTestId("genui-map")).toHaveAttribute("data-pins", "2");
    const rows = within(map).getAllByRole("listitem");
    expect(rows[0]).toHaveTextContent("1Bucharest");
    expect(rows[0]).toHaveTextContent("Romania");
    expect(rows[2]).toHaveTextContent("4 without a known city");
    await waitFor(() => expect(leaflet.L.marker).toHaveBeenCalledTimes(2));
    expect((leaflet.marker.bindPopup.mock.calls as unknown as string[][])[0]?.[0]).toMatch(/<strong>Bucharest<\/strong><br\/>Romania · .*120.* · revenue/);
  });

  it("says when nothing could be placed, and parses defensively", () => {
    render(<AppearanceProvider><InsightView blocks={[{ type: "map", title: "Empty", data: {} }]} /></AppearanceProvider>);
    expect(screen.getByText("Nothing to place on the map.")).toBeInTheDocument();
    const node = parseNode({ type: "map", width: "third", data: { points: [{ name: "x", lat: 1, lon: 2 }] } });
    expect(node).toMatchObject({ width: "full", unplaced: 0, format: "number", points: [{ name: "x", value: null }] });
  });
});
