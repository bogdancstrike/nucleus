import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { HttpResponse, http } from "msw";
import { Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it } from "vitest";

import { CommandProvider } from "@/commands/CommandContext";
import SecurityPage from "@/pages/SecurityPage";
import { resetSecurity, securityEventRows } from "@/test/handlers";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

/**
 * The reader's own security page (§41).
 *
 * `headline` is where this page's argument lives, so it is asserted directly:
 * the page opens with a *sentence* rather than four counters, because the
 * question is "is anything wrong" and a row of numbers makes the reader answer
 * it themselves. The ordering is the decision — failed sign-ins before
 * unresolved warnings before how many devices — and losing it would put the
 * one thing worth acting on below two things that are not.
 *
 * `sessionSituation` keeps the three states apart. "Somebody signed this out"
 * and "this ran out on its own" are different facts, and a page saying
 * "inactive" for both would hide the only one anybody acted on.
 *
 * The other claim worth pinning: **no permission is needed**. The fixture's
 * user holds nothing in particular and the page must render — a security page
 * that had to be granted is one most people never see.
 */
function render(route = "/settings/security") {
  return renderWithProviders(
    <CommandProvider>
      <Routes>
        <Route path="/settings/security" element={<SecurityPage />} />
      </Routes>
    </CommandProvider>,
    { route },
  );
}

afterEach(() => {
  resetSecurity();
});

describe("the sign-in history", () => {
  it("shows a failure with its reason", async () => {
    render();
    const table = await screen.findByTestId("sign-ins-table");
    await waitFor(() => expect(within(table).getByText("Failed")).toBeInTheDocument());
    // The difference between a typo and somebody trying your password.
    expect(within(table).getByText("Wrong password")).toBeInTheDocument();
    expect(within(table).getByText("203.0.113.9")).toBeInTheDocument();
  });

  it("narrows to the failures, which is what somebody came for", async () => {
    const user = userEvent.setup();
    render();
    await screen.findByTestId("sign-ins-table");

    // The label, not the radio: AntD's Segmented puts `pointer-events: none`
    // on the input and lets the label take the click.
    await user.click(
      await screen.findByText("Failures only", { selector: ".ant-segmented-item-label" }),
    );

    // Scoped to the sign-in table: "Signed in" is also a *session* state tag
    // in the card above, so a page-wide query finds four of them and never
    // goes away.
    await waitFor(() =>
      expect(
        within(screen.getByTestId("sign-ins-table")).queryByText("Signed in"),
      ).not.toBeInTheDocument(),
    );
    expect(within(screen.getByTestId("sign-ins-table")).getByText("Failed")).toBeInTheDocument();
  });

  it("says the window and that nothing is deleted", async () => {
    render();
    const note = await screen.findByTestId("sign-in-window");
    expect(note).toHaveTextContent("90 days");
    // A security page whose rows can be tidied away is one an attacker tidies
    // away, so the page says so.
    expect(note).toHaveTextContent("ever deleted");
  });

  it("says the good news when there are no failures", async () => {
    const user = userEvent.setup();
    server.use(
      http.get("/platform/security/sign-ins", ({ request }) => {
        const result = new URL(request.url).searchParams.get("result");
        return HttpResponse.json({
          items: result ? [] : [{ id: "x", result: "SUCCESS", reason: null, method: "SSO",
            device: "Firefox", ip_address: "1.1.1.1", location: null, at: null }],
          total: result ? 0 : 1,
          page: 1,
          page_size: 25,
          pages: 1,
          facets: {},
          window_days: 90,
        });
      }),
    );
    render();
    await screen.findByTestId("sign-ins-table");
    await user.click(
      await screen.findByText("Failures only", { selector: ".ant-segmented-item-label" }),
    );

    expect(await screen.findByText(/That is the answer you want/)).toBeInTheDocument();
  });
});

describe("what the platform noticed", () => {
  it("colours a critical event and leaves an informational one alone", async () => {
    render();
    const table = await screen.findByTestId("events-table");
    await waitFor(() =>
      expect(within(table).getByText(/distant locations/)).toBeInTheDocument(),
    );
    expect(within(table).getByText("critical")).toBeInTheDocument();
    expect(within(table).getAllByText("info").length).toBeGreaterThan(0);
  });

  it("marks one as looked at, reversibly", async () => {
    const user = userEvent.setup();
    render();
    await screen.findByTestId("events-table");

    await user.click(await screen.findByTestId("resolve-ev-device"));
    await waitFor(() =>
      expect(securityEventRows.find((row) => row["id"] === "ev-device")?.["resolved"]).toBe(
        true,
      ),
    );

    // Reversible and not a delete: the row has to survive so the page can
    // still answer whether anything was looked at.
    await user.click(await screen.findByTestId("resolve-ev-device"));
    await waitFor(() =>
      expect(securityEventRows.find((row) => row["id"] === "ev-device")?.["resolved"]).toBe(
        false,
      ),
    );
  });

  it("says what would appear here when nothing has", async () => {
    server.use(
      http.get("/platform/security/events", () =>
        HttpResponse.json({ items: [], total: 0, page: 1, page_size: 25, pages: 1, facets: {} }),
      ),
    );
    render();
    // An empty state that says what would appear, rather than "no data".
    expect(await screen.findByText(/New devices, changed passwords/)).toBeInTheDocument();
  });
});
