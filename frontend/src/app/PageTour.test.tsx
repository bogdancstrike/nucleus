import { act, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { useLocation } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { meWithAi } from "@/test/handlers/assistant";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

import { PageTour, requestTour } from "./PageTour";
import { availableStops, pointsAtSomething, resolveStops } from "./tour/resolveStops";

/** A page with the home tour's first target on it, given a size jsdom lacks. */
function Page({ withTarget = true }: { withTarget?: boolean }) {
  return withTarget ? <section data-testid="waiting">Waiting</section> : null;
}

beforeEach(() => {
  // jsdom lays nothing out; a target with a box is a target on screen.
  vi.spyOn(HTMLElement.prototype, "getBoundingClientRect").mockImplementation(function (this: HTMLElement) {
    const sized = this.dataset["testid"] === "waiting";
    return new DOMRect(0, 0, sized ? 200 : 0, sized ? 80 : 0);
  });
});
afterEach(() => vi.restoreAllMocks());

describe("PageTour", () => {
  it("opens the tour directly without the assistant", async () => {
    renderWithProviders(
      <>
        <Page />
        <PageTour />
      </>,
      { route: "/home" },
    );
    await userEvent.click(await screen.findByRole("button", { name: "Help" }));
    expect(await screen.findByText("What is waiting for you")).toBeInTheDocument();
  });

  it("opens a help panel with the tour and a question box", async () => {
    server.use(meWithAi());
    renderWithProviders(
      <>
        <Page />
        <PageTour variant="side" />
      </>,
      { route: "/home" },
    );
    await new Promise((resolve) => setTimeout(resolve, 50));
    await userEvent.click(await screen.findByRole("button", { name: "Help" }));
    expect(await screen.findByTestId("help-panel")).toBeInTheDocument();
    expect(screen.getByTestId("page-ask")).toBeInTheDocument();
    // The opening and the one target on screen; the two missing are dropped.
    expect(screen.getByTestId("help-take-tour")).toHaveTextContent("Take the tour · 2 stops");
    await userEvent.click(screen.getByTestId("help-take-tour"));
    expect(await screen.findByText("What is waiting for you")).toBeInTheDocument();
  });

  it("offers the question box even where there is no tour", async () => {
    server.use(meWithAi());
    renderWithProviders(<PageTour />, { route: "/nowhere" });
    await new Promise((resolve) => setTimeout(resolve, 50));
    await userEvent.click(await screen.findByRole("button", { name: "Help" }));
    expect(await screen.findByText("No tour for this page yet")).toBeInTheDocument();
  });

  it("does not offer a tour whose every target is missing", async () => {
    server.use(meWithAi());
    renderWithProviders(
      <>
        <Page withTarget={false} />
        <PageTour />
      </>,
      { route: "/home" },
    );
    await new Promise((resolve) => setTimeout(resolve, 50));
    await userEvent.click(await screen.findByRole("button", { name: "Help" }));
    expect(await screen.findByTestId("help-take-tour")).toBeDisabled();
  });

  it("starts the button-less runner on request, as the phone's sheet does", async () => {
    renderWithProviders(
      <>
        <Page />
        <PageTour variant="none" />
      </>,
      { route: "/home" },
    );
    expect(screen.queryByRole("button", { name: "Help" })).not.toBeInTheDocument();
    act(() => requestTour());
    expect(await screen.findByText("What is waiting for you")).toBeInTheDocument();
  });
});

describe("a link that starts the tour", () => {
  it("opens the page's tour from ?tour=1 and takes the parameter out of the address", async () => {
    function Where() {
      const location = useLocation();
      return <span data-testid="where">{location.search || "(none)"}</span>;
    }
    renderWithProviders(
      <>
        <Where />
        <Page />
        <PageTour variant="side" />
      </>,
      { route: "/home?tour=1&keep=1" },
    );
    expect(await screen.findByText("What is waiting for you")).toBeInTheDocument();
    expect(screen.getByTestId("where")).toHaveTextContent("?keep=1");
  });
});

describe("resolving a tour's stops", () => {
  const stops = [
    { title: "Opening", description: "Why." },
    { target: "waiting", title: "Here", description: "Why." },
    { target: "late", title: "Later", description: "Why." },
  ];

  it("keeps the opening and the targets on screen", () => {
    render(<Page />);
    expect(availableStops(stops).map((stop) => stop.title)).toEqual(["Opening", "Here"]);
    expect(pointsAtSomething(stops)).toBe(true);
  });

  it("is nothing to point at when every target is missing", () => {
    expect(pointsAtSomething(stops)).toBe(false);
    // A tour that is only an opening, by design, is still a tour.
    expect(pointsAtSomething([stops[0]!])).toBe(true);
  });

  it("waits for a target the page draws late", async () => {
    vi.spyOn(HTMLElement.prototype, "getBoundingClientRect").mockImplementation(function (this: HTMLElement) {
      const sized = ["waiting", "late"].includes(this.dataset["testid"] ?? "");
      return new DOMRect(0, 0, sized ? 10 : 0, sized ? 10 : 0);
    });
    render(<Page />);
    setTimeout(() => {
      const late = document.createElement("div");
      late.dataset["testid"] = "late";
      document.body.append(late);
    }, 30);
    const ready = await resolveStops(stops, 1000, 10);
    expect(ready.map((stop) => stop.title)).toEqual(["Opening", "Here", "Later"]);
  });

  it("gives up on a target that never comes", async () => {
    render(<Page />);
    const ready = await resolveStops(stops, 40, 10);
    expect(ready.map((stop) => stop.title)).toEqual(["Opening", "Here"]);
  });
});
