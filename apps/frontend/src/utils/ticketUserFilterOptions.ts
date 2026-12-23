import type { User } from "../api/types";
import type { TeamMember } from "../api/users";

export type TicketUserFilterOption = {
  value: string;
  label: string;
};

function sortByName<T extends { name: string }>(items: T[]): T[] {
  return [...items].sort((a, b) => a.name.localeCompare(b.name, undefined, { sensitivity: "base" }));
}

function fromTeamMembers(members: TeamMember[]): TicketUserFilterOption[] {
  return sortByName(members).map((member) => ({
    value: member.id,
    label: member.name,
  }));
}

function fromUsers(users: User[]): TicketUserFilterOption[] {
  return sortByName(users).map((user) => ({
    value: user.id,
    label: user.name,
  }));
}

/** Options for the dashboard user filter (excludes the "all users" empty value). */
export function buildTicketUserFilterOptions(
  currentUser: User,
  teamMembers: TeamMember[],
  allUsersForAdmin: User[] | null,
): TicketUserFilterOption[] {
  if (currentUser.role === "admin" && allUsersForAdmin) {
    return fromUsers(allUsersForAdmin);
  }
  if (currentUser.role === "agent") {
    return fromTeamMembers(teamMembers);
  }
  const hasTeammates = teamMembers.some((member) => member.id !== currentUser.id);
  if (!hasTeammates) {
    return [{ value: currentUser.id, label: currentUser.name }];
  }
  return fromTeamMembers(teamMembers);
}