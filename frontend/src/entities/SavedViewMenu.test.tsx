import { describe, expect, it } from "vitest";

import type { SavedSearch } from "@/api/explorer";
import {
  describeSnapshot,
  nearestPageSize,
  snapshotOf,
} from "@/entities/SavedViewMenu";
import {
  defaultView,
  fitsAList,
  paramsForView,
  statesItsOwnView,
  useEntityView,
} from "@/entities/useEntityView";
import { savedViews } from "@/test/handlers";

/**
 * Saved views on an entity list (§46).
 *
 * The claims:
 *
 * **A view is applied by rewriting the address.** That is what makes it
 * shareable, bookmarkable and indistinguishable from the same question typed
 * by hand — so the test reads the address rather than a component's state.
 *
 * **The reader's own default decides what an empty address shows, and nothing
 * else does.** Not a colleague's default, not one built in the rule builder,
 * and not any address that already says what to show.
 *
 * **A view carrying a rule tree is a link, not an application.** Six facet
 * selects cannot express "overdue OR unassigned", so applying it as filters
 * would show a different set of rows under its name.
 */

const VIEWS = savedViews as unknown as SavedSearch[];

describe("the pure parts", () => {
  it("snaps a page size to one the server accepts", () => {
    // A card grid pages in twelves and twenty-fours because that fills its
    // rows; a saved search may only carry the server's set, and a 400 is not
    // something the reader can act on.
    expect(nearestPageSize(24)).toBe(25);
    expect(nearestPageSize(12)).toBe(10);
    expect(nearestPageSize(96)).toBe(100);
    expect(nearestPageSize(50)).toBe(50);
  });

  it("records the question and the layout, and no rule tree", () => {
    const snapshot = snapshotOf({
      request: { resource_type: "task", columns: ["reference", "title"] },
      filters: { status: "TODO" },
      term: "audit",
      sort: "due_date",
      order: "asc",
      pageSize: 24,
    } as unknown as ReturnType<typeof useEntityView>);

    expect(snapshot).toEqual({
      resource_type: "task",
      condition_tree: null,
      filters: { status: "TODO" },
      query_text: "audit",
      sort: "due_date",
      order: "asc",
      columns: ["reference", "title"],
      page_size: 25,
      view_mode: "table",
    });
  });

  it("says there is nothing to save when the dataset has not answered", () => {
    expect(snapshotOf({ request: null } as unknown as ReturnType<typeof useEntityView>)).toBeNull();
  });

  it("describes what is about to be saved", () => {
    const said = describeSnapshot({
      filters: { status: "TODO", priority: "HIGH" },
      term: "audit",
      sort: "due_date",
    } as unknown as ReturnType<typeof useEntityView>);
    expect(said).toBe("2 filters · “audit” · sorted by due date");
  });

  it("turns a view into the address that shows it", () => {
    const params = paramsForView(VIEWS[1]!);
    expect(params.get("f.priority")).toBe("CRITICAL");
    expect(params.get("q")).toBe("audit");
    expect(params.get("sort")).toBe("priority");
    expect(params.get("page_size")).toBe("50");
    expect(params.get("view")).toBe(VIEWS[1]!.id);
  });

  it("drops a filter value an address cannot carry", () => {
    // A search saved from the Data Explorer may hold anything in `filters`,
    // and `f.owner=[object Object]` is a filter that matches nothing under a
    // name that promises rows.
    const params = paramsForView({
      ...VIEWS[0]!,
      filters: { status: "TODO", owner: { id: "x" }, blank: "", tags: ["a"], page: 2 },
    });
    expect(params.get("f.status")).toBe("TODO");
    expect(params.get("f.page")).toBe("2");
    expect(params.has("f.owner")).toBe(false);
    expect(params.has("f.blank")).toBe(false);
    expect(params.has("f.tags")).toBe(false);
  });

  it("knows an address that already says what to show", () => {
    expect(statesItsOwnView(new URLSearchParams(""))).toBe(false);
    expect(statesItsOwnView(new URLSearchParams("tab=activity"))).toBe(false);
    expect(statesItsOwnView(new URLSearchParams("f.status=TODO"))).toBe(true);
    expect(statesItsOwnView(new URLSearchParams("q=audit"))).toBe(true);
    expect(statesItsOwnView(new URLSearchParams("view=abc"))).toBe(true);
  });

  it("applies only the reader's own default, and only if a list can show it", () => {
    expect(defaultView(VIEWS)?.name).toBe("Critical only");
    // A colleague's default decides what their list opens with, not everyone's.
    expect(defaultView(VIEWS.filter((view) => !view.can_edit))).toBeUndefined();
    // And a default built in the rule builder cannot be shown as facets.
    const treeDefault = { ...VIEWS[2]!, is_default: true };
    expect(defaultView([treeDefault])).toBeUndefined();
    expect(fitsAList(treeDefault)).toBe(false);
    expect(fitsAList(VIEWS[0]!)).toBe(true);
  });
});
