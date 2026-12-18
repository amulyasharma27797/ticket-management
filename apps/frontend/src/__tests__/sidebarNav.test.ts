import { describe, expect, it } from "vitest";

import { SIDEBAR_NAV_ITEMS } from "../utils/sidebarNav";

describe("sidebarNav", () => {
  it("only exposes required sidebar links", () => {
    expect(SIDEBAR_NAV_ITEMS).toHaveLength(2);
    expect(SIDEBAR_NAV_ITEMS[0]?.label).toBe("Chaser");
    expect(SIDEBAR_NAV_ITEMS[1]?.label).toBe("Docs");
    expect(SIDEBAR_NAV_ITEMS[1]?.external).toBe(true);
  });
});
