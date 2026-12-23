import { describe, expect, it } from "vitest";

import type { User } from "../api/types";
import type { TeamMember } from "../api/users";
import { buildTicketUserFilterOptions } from "../utils/ticketUserFilterOptions";

const self: User = {
  id: "u-self",
  name: "Self User",
  email: "self@example.com",
  role: "user",
};

const teammate: TeamMember = {
  id: "u-team",
  name: "Team Mate",
  role: "agent",
  isDefault: false,
};

describe("buildTicketUserFilterOptions", () => {
  it("returns only self when the user has no teammates", () => {
    expect(buildTicketUserFilterOptions(self, [self as TeamMember], null)).toEqual([
      { value: "u-self", label: "Self User" },
    ]);
  });

  it("returns team members for a regular user on a team", () => {
    const options = buildTicketUserFilterOptions(self, [self as TeamMember, teammate], null);
    expect(options).toEqual([
      { value: "u-self", label: "Self User" },
      { value: "u-team", label: "Team Mate" },
    ]);
  });

  it("returns all users for admin when the list is loaded", () => {
    const admin: User = { ...self, id: "u-admin", role: "admin", name: "Admin" };
    const allUsers: User[] = [
      admin,
      { id: "u-b", name: "Beta", email: "b@x.com", role: "user" },
    ];
    expect(buildTicketUserFilterOptions(admin, [], allUsers)).toEqual([
      { value: "u-admin", label: "Admin" },
      { value: "u-b", label: "Beta" },
    ]);
  });
});