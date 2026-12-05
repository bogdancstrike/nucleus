import { screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { renderWithProviders } from "@/test/render";

import { LIVE_PREVIEWS, LivePreviewFrame, loadPreview } from ".";

vi.mock("echarts-for-react", () => ({ default: () => <div data-testid="echarts" /> }));
const leaflet = vi.hoisted(() => {
  const map = { setView: vi.fn(), fitBounds: vi.fn(), remove: vi.fn(), invalidateSize: vi.fn(), on: vi.fn(), off: vi.fn() };
  const marker = { bindPopup: vi.fn(() => marker), addTo: vi.fn(() => marker) };
  return { default: { map: vi.fn(() => map), tileLayer: vi.fn(() => ({ addTo: vi.fn() })), marker: vi.fn(() => marker), divIcon: vi.fn((o: unknown) => o), latLngBounds: vi.fn((b: unknown) => b) } };
});
vi.mock("leaflet", () => ({ ...leaflet, ...leaflet.default }));
vi.mock("leaflet/dist/leaflet.css", () => ({}));

/**
 * Every tour preview loads as its own chunk and draws real content from its
 * sample data — none of them may come out empty or fall back to the failure line.
 */
describe("the tour's live previews", () => {
  it.each(LIVE_PREVIEWS)("%s draws its sample content", async (name) => {
    await loadPreview(name);
    const { container } = renderWithProviders(<LivePreviewFrame name={name} />);
    const body = () => container.querySelector(".nx-ob-live-body")!;
    await waitFor(() => expect(body().querySelector(".ant-skeleton")).toBeNull());
    expect(body().querySelector(".nx-ob-live-failed")).toBeNull();
    expect((body().textContent ?? "").trim().length, name).toBeGreaterThan(20);
  });

  it("draws the pages' real components, inert, behind a label saying it is sample data", async () => {
    renderWithProviders(<><LivePreviewFrame name="rules" /><LivePreviewFrame name="approvals" /><LivePreviewFrame name="notifications" /></>);
    expect(await screen.findByRole("region", { name: "Root group", hidden: true })).toBeInTheDocument();
    expect((await screen.findAllByTestId("approval-row", {}, { timeout: 4000 })).length).toBe(3);
    expect((await screen.findAllByTestId("notification-row")).length).toBe(4);
    for (const stage of document.querySelectorAll(".nx-ob-stage-page")) expect(stage).toHaveAttribute("inert");
    expect(screen.getAllByText(/drawn by its own components with sample data/).length).toBe(3);
  });
});
