import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { Route, Routes, useLocation } from "react-router-dom";
import { afterEach, describe, expect, it } from "vitest";

import { CommandProvider } from "@/commands/CommandContext";
import MailPage from "@/pages/MailPage";
import { currentUser, mailThreads, resetMail } from "@/test/handlers";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

/**
 * The mailbox (§14–§16).
 *
 * What is worth asserting is what the *page* decides: that every folder is
 * listed with its unread count, that opening an unread thread updates the list
 * behind it, that the bulk bar arrives with a count on it, that a draft is
 * offered as a draft, and that sending says where the message actually goes.
 *
 * The two rules with an answer worth stating exactly — who a thread is *with*,
 * and what a reply starts as — are pure functions, asserted as such.
 */
function Address() {
  const location = useLocation();
  return <span data-testid="address">{location.pathname + location.search}</span>;
}

function render(route = "/mail") {
  return renderWithProviders(
    <CommandProvider>
      <Address />
      <Routes>
        <Route path="/mail" element={<MailPage />} />
      </Routes>
    </CommandProvider>,
    { route },
  );
}

afterEach(() => resetMail());

describe("reading a conversation", () => {
  async function open(testid: string) {
    const user = userEvent.setup();
    render();
    await screen.findByTestId("thread-list");
    await user.click(screen.getByTestId(testid));
    return { user, reader: await screen.findByTestId("thread-reader") };
  }

  it("opens the newest message and collapses the earlier ones", async () => {
    const { reader } = await open("open-thread-2");

    // A thread is opened to read the newest thing in it.
    expect(within(reader).getByTestId("latest-message")).toHaveTextContent("Newest.");
    expect(within(reader).getByTestId("earlier-messages")).toBeInTheDocument();
    expect(within(reader).queryByText("Oldest.")).not.toBeInTheDocument();
  });

  it("offers Reply on a message and Edit on a draft", async () => {
    const { reader } = await open("open-thread-2");
    expect(within(reader).getByTestId("reply")).toBeInTheDocument();
    expect(within(reader).queryByTestId("edit-draft")).not.toBeInTheDocument();
  });

  it("bins a conversation rather than deleting it outright", async () => {
    const { user } = await open("open-thread-2");
    await user.click(screen.getByTestId("bin-thread"));

    // One press bins it. A single irreversible delete is the gesture people
    // most often regret.
    await waitFor(() =>
      expect(mailThreads.find((item) => item["id"] === "thread-2")?.["folder"]).toBe(
        "TRASH",
      ),
    );
  });
});

describe("writing a message", () => {
  it("says where a sent message actually goes, before it is sent", async () => {
    const user = userEvent.setup();
    render();

    await screen.findByTestId("thread-list");
    await user.click(screen.getByTestId("compose"));

    const composer = await screen.findByTestId("composer");
    expect(composer).toBeInTheDocument();
    // On the way in, not discovered afterwards: there is no transport here.
    expect(screen.getByText("Sending puts this in your Outbox")).toBeInTheDocument();
  });

  it("offers Save as draft beside Send, so nothing has to be finished now", async () => {
    const user = userEvent.setup();
    render();

    await screen.findByTestId("thread-list");
    await user.click(screen.getByTestId("compose"));
    await screen.findByTestId("composer");

    expect(screen.getByTestId("save-draft")).toBeInTheDocument();
    expect(screen.getByTestId("send")).toBeInTheDocument();
  });

  it("refuses to send without a recipient, naming what is missing", async () => {
    const user = userEvent.setup();
    render();

    await screen.findByTestId("thread-list");
    await user.click(screen.getByTestId("compose"));
    await screen.findByTestId("composer");
    await user.click(screen.getByTestId("send"));

    expect(
      await screen.findByText("A message needs somebody to go to"),
    ).toBeInTheDocument();
  });

  it("warns about placeholders still in the body", async () => {
    const user = userEvent.setup();
    render();

    await screen.findByTestId("thread-list");
    await user.click(screen.getByTestId("compose"));
    const composer = await screen.findByTestId("composer");
    // Pasted rather than typed: `userEvent.type` reads `{{` as an escaped
    // brace, so typing a placeholder produces `{ name }` and asserts nothing.
    await user.click(within(composer).getByLabelText("Message"));
    await user.paste("Dear {{ name }}, hello.");

    // Named before the send, not discovered by whoever receives it.
    expect(await screen.findByTestId("unfilled")).toHaveTextContent("{{ name }}");
  });

  it("saves a draft and lands on it in the drafts folder", async () => {
    const user = userEvent.setup();
    render();

    await screen.findByTestId("thread-list");
    await user.click(screen.getByTestId("compose"));
    const composer = await screen.findByTestId("composer");
    await user.type(within(composer).getByLabelText("Subject"), "Mail page test");
    await user.type(within(composer).getByLabelText("Message"), "Half a thought.");
    await user.click(screen.getByTestId("save-draft"));

    await waitFor(() =>
      expect(mailThreads.some((item) => item["subject"] === "Mail page test")).toBe(true),
    );
    // And the address followed it, so the draft is not somewhere the reader
    // has to go looking for.
    await waitFor(() =>
      expect(screen.getByTestId("address")).toHaveTextContent("folder=DRAFTS"),
    );
  });

  it("puts the reading pane where the reader asked for it (§40)", async () => {
    // The preference travels with the account, so the page reads it from the
    // profile rather than from this browser — which is why the fixture is
    // patched rather than a local value set.
    server.use(
      http.get("/platform/api/me", ({ request }) =>
        HttpResponse.json(
          {
            ...currentUser,
            preferences: {
              ...currentUser.preferences,
              mail: { ...currentUser.preferences.mail, preview: "off" },
            },
          },
          { headers: { "X-Correlation-Id": request.headers.get("X-Correlation-Id") ?? "" } },
        ),
      ),
    );

    const user = userEvent.setup();
    render("/mail");
    await screen.findByTestId("thread-list");

    // With no pane, the list and the reader are the same column: opening
    // something replaces the list rather than sitting beside it.
    expect(screen.getByTestId("mail-reader")).not.toBeVisible();
    await user.click(await screen.findByTestId(`open-${String(mailThreads[0]!["id"])}`));

    await waitFor(() => expect(screen.getByTestId("mail-list")).not.toBeVisible());
    // And there is a way back, because a subject with no way out is a page
    // somebody reaches for the browser button on.
    expect(await screen.findByTestId("back-to-list")).toBeInTheDocument();
  });
});
