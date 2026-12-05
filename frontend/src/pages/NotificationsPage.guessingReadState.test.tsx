import { describe, expect, it } from "vitest";

import { withReadState } from "@/pages/NotificationsPage/model";
import { notificationRows } from "@/test/handlers";

describe("guessing a read state", () => {
  it("moves the row and the count together, and never below zero", () => {
    const page = {
      items: [
        { ...notificationRows[0]!, id: "n1", is_read: false },
        { ...notificationRows[1]!, id: "n2", is_read: true },
      ],
      total: 2,
      page: 1,
      page_size: 25,
      pages: 1,
      unread: 1,
      by_category: {},
      by_severity: {},
      recent_unread: 1,
    } as unknown as Parameters<typeof withReadState>[0];

    const read = withReadState(page, "n1", true);
    expect(read.items[0]!.is_read).toBe(true);
    expect(read.unread).toBe(0);
    // Marking an already-read row read changes nothing, so the count cannot
    // drift by clicking twice.
    expect(withReadState(read, "n1", true)).toBe(read);
    // And a guess never produces "-1 unread", which is worse than a stale one.
    expect(withReadState(read, "n2", true).unread).toBe(0);
    // Unmarking puts it back.
    expect(withReadState(read, "n1", false).unread).toBe(1);
  });

  it("leaves a page that does not hold the row alone", () => {
    const page = { items: [], unread: 3 } as unknown as Parameters<typeof withReadState>[0];
    expect(withReadState(page, "missing", true)).toBe(page);
  });
});
