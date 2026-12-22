export const TICKET_LIST_REFRESH_EVENT = "ticketflow:ticket-list-refresh";

export function notifyTicketListChanged(): void {
  window.dispatchEvent(new CustomEvent(TICKET_LIST_REFRESH_EVENT));
}