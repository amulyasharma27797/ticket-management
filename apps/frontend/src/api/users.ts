import { apiFetch } from "./client";
import type { User } from "./types";

export type TeamMember = {
  id: string;
  name: string;
  role: "admin" | "agent" | "user";
  isDefault: boolean;
};

export async function fetchTeamMembers(): Promise<TeamMember[]> {
  return apiFetch<TeamMember[]>("/users/team");
}

export async function fetchUsers(): Promise<User[]> {
  return apiFetch<User[]>("/users");
}
