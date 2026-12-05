import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { useLocation, useNavigate } from "react-router-dom";
import { describe, expect, it } from "vitest";

import { renderWithProviders } from "@/test/render";

import { useUrlParam, useUrlParams } from "..";

function Address() {
  const location = useLocation();
  const navigate = useNavigate();
  return (
    <>
      <span data-testid="address">{location.search}</span>
      <button onClick={() => navigate(-1)}>back</button>
    </>
  );
}

function Tabs({ place = false }: { place?: boolean }) {
  const [tab, setTab] = useUrlParam("tab", { fallback: "overview", allowed: ["overview", "history", "files"], place });
  const [q, setQ] = useUrlParam<string>("q", { fallback: "" });
  const { set } = useUrlParams();
  return (
    <>
      <Address />
      <span data-testid="tab">{tab}</span>
      <span data-testid="q">{q}</span>
      <button onClick={() => setTab("history")}>history</button>
      <button onClick={() => setTab("overview")}>overview</button>
      <button onClick={() => setTab(null)}>clear tab</button>
      <button onClick={() => setQ("open")}>search</button>
      <button onClick={() => set({ tab: null, q: null })}>clear all</button>
    </>
  );
}

describe("useUrlParam", () => {
  it("reads the address, and the fallback for a missing or unknown value", () => {
    const { unmount } = renderWithProviders(<Tabs />, { route: "/x?tab=files&q=hi" });
    expect(screen.getByTestId("tab")).toHaveTextContent("files");
    expect(screen.getByTestId("q")).toHaveTextContent("hi");
    unmount();
    renderWithProviders(<Tabs />, { route: "/x?tab=nonsense" });
    expect(screen.getByTestId("tab")).toHaveTextContent("overview");
  });

  it("writes the value, removes the fallback, and leaves the other keys alone", async () => {
    renderWithProviders(<Tabs />, { route: "/x?keep=1" });
    await userEvent.click(screen.getByText("history"));
    expect(screen.getByTestId("address")).toHaveTextContent("?keep=1&tab=history");
    await userEvent.click(screen.getByText("overview"));
    expect(screen.getByTestId("address")).toHaveTextContent("?keep=1");
    await userEvent.click(screen.getByText("history"));
    await userEvent.click(screen.getByText("clear tab"));
    expect(screen.getByTestId("address").textContent).toBe("?keep=1");
  });

  it("pushes a place, so back returns to it, and replaces anything else", async () => {
    renderWithProviders(<Tabs place />, { route: "/x" });
    await userEvent.click(screen.getByText("search"));
    await userEvent.click(screen.getByText("history"));
    expect(screen.getByTestId("address")).toHaveTextContent("?q=open&tab=history");
    await userEvent.click(screen.getByText("back"));
    // The search replaced; the tab pushed — back undoes only the tab.
    expect(screen.getByTestId("address").textContent).toBe("?q=open");
  });

  it("clears several keys at once", async () => {
    renderWithProviders(<Tabs />, { route: "/x?tab=files&q=a&keep=1" });
    await userEvent.click(screen.getByText("clear all"));
    expect(screen.getByTestId("address").textContent).toBe("?keep=1");
  });
});
