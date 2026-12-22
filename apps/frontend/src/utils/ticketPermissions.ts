import type { User } from "../api/types";
import type { Ticket } from "../api/ticketTypes";

export function isAdminUser(user: User | null): boolean {
  return user?.role === "admin";
}

export function canUserChangeTicketStatus(
  user: User | null,
  ticket: Pick<Ticket, "createdById">,
): boolean {
  if (!user) return false;
  if (user.role === "admin" || user.role === "agent") return true;
  return user.id === ticket.createdById;
}

export function canDragTicketOnBoard(user: User | null, ticket: Pick<Ticket, "createdById">): boolean {
  return canUserChangeTicketStatus(user, ticket);
}

export function canChangeTicketStatusOnDetail(
  user: User | null,
  ticket: Pick<Ticket, "createdById"> | null,
): boolean {
  if (!ticket) return false;
  return canUserChangeTicketStatus(user, ticket);
}

/** Creators plus agents/admins may change assignee on the ticket detail page. */
export function canManageTicketAssignee(
  user: User | null,
  ticket: Pick<Ticket, "createdById"> | null,
): boolean {
  if (!user || !ticket) return false;
  if (user.role === "admin" || user.role === "agent") return true;
  return user.id === ticket.createdById;
}

/** @deprecated Use canDragTicketOnBoard with a ticket */
export function canManageTicketStatus(user: User | null): boolean {
  return user?.role === "admin" || user?.role === "agent" || user?.role === "user";
}