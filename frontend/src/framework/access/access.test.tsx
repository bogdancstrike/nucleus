import { screen, waitFor } from "@testing-library/react";
import { HttpResponse, delay, http } from "msw";
import { Route, Routes } from "react-router-dom";
import { describe, expect, it } from "vitest";

import { currentUser } from "@/test/handlers";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

import { FeatureRequired, Gate, PermissionRequired, RoleRequired, RouteGuard, useAccess, useCan, useFeatureOn, useRole } from "..";

/**
 * The access gates: who sees what (§framework).
 *
 * The fixture reader is an ADMINISTRATOR holding `records.view` and
 * `users.view` but not `tasks.manage`, with `saved-views` on and `kanban-board`
 * switched off for these tests.
 */
const asReader = (patch: Partial<typeof currentUser> = {}) =>
  server.use(
    http.get("/platform/api/me", () =>
      HttpResponse.json({ ...currentUser, features: { ...currentUser.features, "kanban-board": false }, ...patch }),
    ),
  );

/** A hook's answer, read inside the same providers the pages have. */
function readHook<T>(hook: () => T): { current: T } {
  const result = {} as { current: T };
  function Capture() {
    result.current = hook();
    return null;
  }
  renderWithProviders(<Capture />);
  return result;
}

describe("useCan", () => {
  it("answers a single permission, any of several, and all of several", async () => {
    asReader();
    const result = readHook(() => ({
        one: useCan("records.view"),
        missing: useCan("tasks.manage"),
        any: useCan(["tasks.manage", "users.view"]),
        all: useCan(["tasks.manage", "users.view"], "all"),
        allHeld: useCan(["records.view", "users.view"], "all"),
        nothing: useCan([]),
      }));
    await waitFor(() => expect(result.current.one).toBe(true));
    expect(result.current).toEqual({ one: true, missing: false, any: true, all: false, allHeld: true, nothing: true });
  });
});

describe("useRole and useFeatureOn", () => {
  it("matches the role code without regard to case, and needs every flag named", async () => {
    asReader();
    const result = readHook(() => ({
        exact: useRole("ADMINISTRATOR"),
        lower: useRole(["viewer", "administrator"]),
        other: useRole(["VIEWER"]),
        none: useRole([]),
        on: useFeatureOn("saved-views"),
        off: useFeatureOn(["saved-views", "kanban-board"]),
      }));
    await waitFor(() => expect(result.current.exact).toBe(true));
    expect(result.current).toEqual({ exact: true, lower: true, other: false, none: true, on: true, off: false });
  });

  it("is no role at all before the profile arrives", () => {
    server.use(http.get("/platform/api/me", async () => { await delay("infinite"); return HttpResponse.json({}); }));
    const result = readHook(() => useRole("ADMINISTRATOR"));
    expect(result.current).toBe(false);
  });
});

describe("useAccess", () => {
  it("names the reason: a switched-off feature first, then the role, then the missing permissions", async () => {
    asReader();
    const result = readHook(() => ({
        feature: useAccess({ features: "kanban-board", roles: "VIEWER", permissions: "tasks.manage" }).refusal,
        role: useAccess({ roles: "VIEWER", permissions: "tasks.manage" }).refusal,
        permission: useAccess({ permissions: ["tasks.manage", "records.view", "x.y"], match: "all" }).refusal,
        fine: useAccess({ permissions: "records.view", roles: "ADMINISTRATOR", features: "saved-views" }),
      }));
    await waitFor(() => expect(result.current.fine.allowed).toBe(true));
    expect(result.current.feature).toEqual({ reason: "feature" });
    expect(result.current.role).toEqual({ reason: "role", roles: ["VIEWER"] });
    expect(result.current.permission).toEqual({ reason: "permission", missing: ["tasks.manage", "x.y"] });
    expect(result.current.fine).toEqual({ allowed: true, loading: false, refusal: null });
  });
});

describe("the gates", () => {
  it("RoleRequired draws its children for one of the roles, the fallback otherwise", async () => {
    asReader();
    renderWithProviders(
      <>
        <RoleRequired roles={["ADMINISTRATOR", "MANAGER"]}>admin content</RoleRequired>
        <RoleRequired roles="VIEWER" fallback={<span>viewers only</span>}>viewer content</RoleRequired>
      </>,
    );
    expect(await screen.findByText("admin content")).toBeInTheDocument();
    expect(screen.getByText("viewers only")).toBeInTheDocument();
    expect(screen.queryByText("viewer content")).not.toBeInTheDocument();
  });

  it("PermissionRequired takes any by default and all on request", async () => {
    asReader();
    renderWithProviders(
      <>
        <PermissionRequired permissions={["tasks.manage", "records.view"]}><span>any held</span></PermissionRequired>
        <PermissionRequired permissions={["tasks.manage", "records.view"]} match="all" fallback={<span>not all</span>}><span>all held</span></PermissionRequired>
        <PermissionRequired permissions="tasks.manage"><span>never</span></PermissionRequired>
      </>,
    );
    expect(await screen.findByText("any held")).toBeInTheDocument();
    expect(screen.getByText("not all")).toBeInTheDocument();
    expect(screen.queryByText("all held")).not.toBeInTheDocument();
    expect(screen.queryByText("never")).not.toBeInTheDocument();
  });

  it("FeatureRequired follows the reader's flags", async () => {
    asReader();
    renderWithProviders(
      <>
        <FeatureRequired features="saved-views"><span>views on</span></FeatureRequired>
        <FeatureRequired features="kanban-board" fallback={<span>board off</span>}><span>board on</span></FeatureRequired>
      </>,
    );
    expect(await screen.findByText("views on")).toBeInTheDocument();
    expect(screen.getByText("board off")).toBeInTheDocument();
  });

  it("draws neither the content nor the fallback while the profile loads, unless told what to draw", async () => {
    server.use(http.get("/platform/api/me", async () => { await delay("infinite"); return HttpResponse.json({}); }));
    renderWithProviders(
      <>
        <Gate permissions="records.view" fallback="refused">allowed</Gate>
        <Gate permissions="records.view" loading={<span>checking</span>}>allowed too</Gate>
      </>,
    );
    expect(await screen.findByText("checking")).toBeInTheDocument();
    expect(screen.queryByText("refused")).not.toBeInTheDocument();
    expect(screen.queryByText("allowed")).not.toBeInTheDocument();
  });
});

describe("RouteGuard", () => {
  const routes = (
    <Routes>
      <Route element={<RouteGuard permissions="records.view" />}>
        <Route path="/ok" element={<div>the page</div>} />
      </Route>
      <Route path="/missing" element={<RouteGuard permissions={["tasks.manage"]}><div>secret</div></RouteGuard>} />
      <Route path="/role" element={<RouteGuard roles="VIEWER"><div>viewer page</div></RouteGuard>} />
      <Route path="/off" element={<RouteGuard features="kanban-board"><div>board</div></RouteGuard>} />
    </Routes>
  );

  it("renders the matched child through the outlet when allowed", async () => {
    asReader();
    renderWithProviders(routes, { route: "/ok" });
    expect(await screen.findByText("the page")).toBeInTheDocument();
  });

  it("refuses with the permission that was missing", async () => {
    asReader();
    renderWithProviders(routes, { route: "/missing" });
    expect(await screen.findByTestId("problem-forbidden")).toBeInTheDocument();
    expect(screen.getByTestId("problem-forbidden")).toHaveTextContent("tasks.manage");
    expect(screen.queryByText("secret")).not.toBeInTheDocument();
  });

  it("refuses a role it does not admit, naming no permission", async () => {
    asReader();
    renderWithProviders(routes, { route: "/role" });
    expect(await screen.findByTestId("problem-forbidden")).toBeInTheDocument();
  });

  it("says switched off for a flag that is off", async () => {
    asReader();
    renderWithProviders(routes, { route: "/off" });
    expect(await screen.findByTestId("problem-switched_off")).toBeInTheDocument();
  });

  it("waits for the profile rather than refusing early", () => {
    server.use(http.get("/platform/api/me", async () => { await delay("infinite"); return HttpResponse.json({}); }));
    renderWithProviders(routes, { route: "/missing" });
    expect(screen.queryByTestId("problem-forbidden")).not.toBeInTheDocument();
  });
});

