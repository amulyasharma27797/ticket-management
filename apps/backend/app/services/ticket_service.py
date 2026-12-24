from math import ceil
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, NotFoundError, TicketNotEditableError
from app.models.enums import TicketPriority, TicketStatus, UserRole
from app.models.ticket import Ticket
from app.models.user import User
from app.repositories.ticket_repository import TicketRepository
from app.repositories.user_repository import UserRepository
from app.schemas.ticket import (
    TicketAssignRequest,
    TicketCreateRequest,
    TicketDescriptionUpdateRequest,
    TicketPriorityUpdateRequest,
    TicketResponse,
    TicketStatsResponse,
    TicketStatusUpdateRequest,
    TicketTitleUpdateRequest,
)
from app.services.ticket_state_machine import validate_status_transition
from app.utils.csv_export import format_tickets_csv

TERMINAL_STATUSES = {TicketStatus.CLOSED, TicketStatus.CANCELLED}


class TicketService:
    def __init__(self, db: Session) -> None:
        self.tickets = TicketRepository(db)
        self.users = UserRepository(db)

    def create_ticket(self, current_user: User, payload: TicketCreateRequest) -> TicketResponse:
        ticket = self.tickets.create(
            title=payload.title,
            description=payload.description,
            priority=payload.priority,
            created_by_id=current_user.id,
        )
        return self._to_response(ticket)

    def get_ticket(self, current_user: User, ticket_id: UUID) -> TicketResponse:
        ticket = self._get_visible_ticket(current_user, ticket_id)
        return self._to_response(ticket)

    def list_tickets(
        self,
        current_user: User,
        *,
        page: int = 1,
        page_size: int = 50,
        search: str | None = None,
        status: TicketStatus | None = None,
        priority: TicketPriority | None = None,
        user_id: UUID | None = None,
    ) -> tuple[list[TicketResponse], dict[str, int]]:
        if user_id is not None:
            self._ensure_user_filter_allowed(current_user, user_id)
        limit = min(page_size, 100)
        offset = (page - 1) * limit
        tickets, total = self.tickets.list_visible(
            current_user,
            limit=limit,
            offset=offset,
            search=search,
            status=status,
            priority=priority,
            user_id=user_id,
        )
        total_pages = ceil(total / limit) if total else 0
        meta = {
            "page": page,
            "pageSize": limit,
            "total": total,
            "totalPages": total_pages,
        }
        return [self._to_response(ticket) for ticket in tickets], meta

    def list_tickets_scoped(
        self,
        current_user: User,
        *,
        scope: str,
        subject_user_id: UUID,
        limit: int = 20,
    ) -> tuple[list[TicketResponse], int]:
        """Assistant list: created_by | assigned_to | involving (created or assigned)."""
        self._ensure_user_filter_allowed(current_user, subject_user_id)
        limit = min(max(limit, 1), 50)
        kwargs: dict = {"limit": limit, "offset": 0}
        if scope == "created_by":
            kwargs["created_by_id"] = subject_user_id
        elif scope == "assigned_to":
            kwargs["assigned_to_id"] = subject_user_id
        elif scope == "involving":
            kwargs["user_id"] = subject_user_id
        else:
            raise ValueError(f"Unknown list scope: {scope}")

        tickets, total = self.tickets.list_visible(current_user, **kwargs)
        return [self._to_response(ticket) for ticket in tickets], total

    def get_ticket_stats(self, current_user: User) -> TicketStatsResponse:
        total, by_status, by_priority = self.tickets.get_visible_stats(current_user)
        return TicketStatsResponse(total=total, by_status=by_status, by_priority=by_priority)

    def export_created_tickets_csv(self, current_user: User) -> str:
        tickets = self.tickets.list_created_by_user(current_user.id)
        responses = [self._to_response(ticket) for ticket in tickets]
        return format_tickets_csv(responses)

    def update_title(
        self, current_user: User, ticket_id: UUID, payload: TicketTitleUpdateRequest
    ) -> TicketResponse:
        ticket = self._get_editable_ticket(current_user, ticket_id)
        ticket.title = payload.title
        return self._to_response(self.tickets.save(ticket))

    def update_description(
        self, current_user: User, ticket_id: UUID, payload: TicketDescriptionUpdateRequest
    ) -> TicketResponse:
        ticket = self._get_editable_ticket(current_user, ticket_id)
        ticket.description = payload.description
        return self._to_response(self.tickets.save(ticket))

    def update_priority(
        self, current_user: User, ticket_id: UUID, payload: TicketPriorityUpdateRequest
    ) -> TicketResponse:
        ticket = self._get_editable_ticket(current_user, ticket_id)
        ticket.priority = payload.priority
        return self._to_response(self.tickets.save(ticket))

    def update_status(
        self, current_user: User, ticket_id: UUID, payload: TicketStatusUpdateRequest
    ) -> TicketResponse:
        ticket = self._get_visible_ticket(current_user, ticket_id)
        if not self._can_change_status(current_user, ticket):
            raise ForbiddenError(
                "Only admins, agents, or the ticket creator can change ticket status"
            )
        validate_status_transition(ticket.status, payload.status)
        ticket.status = payload.status
        return self._to_response(self.tickets.save(ticket))

    def assign_ticket(
        self, current_user: User, ticket_id: UUID, payload: TicketAssignRequest
    ) -> TicketResponse:
        ticket = self._get_visible_ticket(current_user, ticket_id)
        self._ensure_editable(ticket)
        if not self._can_reassign_ticket(current_user, ticket):
            raise ForbiddenError(
                "Only admins, agents, or the ticket creator can change the assignee"
            )

        if payload.assigned_to_id is not None:
            assignee = self.users.get_by_id(payload.assigned_to_id)
            if assignee is None:
                raise NotFoundError("Assignee not found")
            if assignee.role not in {UserRole.USER, UserRole.AGENT, UserRole.ADMIN}:
                raise ForbiddenError("Assignee must be a registered user")

        ticket.assigned_to_id = payload.assigned_to_id
        return self._to_response(self.tickets.save(ticket))

    def _ensure_user_filter_allowed(self, current_user: User, user_id: UUID) -> None:
        if current_user.role in {UserRole.ADMIN, UserRole.AGENT}:
            if self.users.get_by_id(user_id) is None:
                raise NotFoundError("User not found")
            return
        if user_id == current_user.id:
            return
        team_ids = {member.id for member in self.users.list_team_members()}
        if user_id not in team_ids:
            raise ForbiddenError("Cannot filter by this user")

    def _get_visible_ticket(self, current_user: User, ticket_id: UUID) -> Ticket:
        ticket = self.tickets.get_by_id(ticket_id)
        if ticket is None or not self._can_view(current_user, ticket):
            raise NotFoundError("Ticket not found")
        return ticket

    def _get_editable_ticket(
        self, current_user: User, ticket_id: UUID, *, allow_assignee: bool = False
    ) -> Ticket:
        ticket = self._get_visible_ticket(current_user, ticket_id)
        self._ensure_editable(ticket)
        if not self._can_edit(current_user, ticket, allow_assignee=allow_assignee):
            raise ForbiddenError("You do not have permission to edit this ticket")
        return ticket

    def _can_view(self, current_user: User, ticket: Ticket) -> bool:
        if current_user.role in {UserRole.ADMIN, UserRole.AGENT}:
            return True
        return ticket.created_by_id == current_user.id or ticket.assigned_to_id == current_user.id

    def _can_change_status(self, current_user: User, ticket: Ticket) -> bool:
        if current_user.role in {UserRole.ADMIN, UserRole.AGENT}:
            return True
        return ticket.created_by_id == current_user.id

    def _can_reassign_ticket(self, current_user: User, ticket: Ticket) -> bool:
        if current_user.role in {UserRole.ADMIN, UserRole.AGENT}:
            return True
        return ticket.created_by_id == current_user.id

    def _can_edit(
        self, current_user: User, ticket: Ticket, *, allow_assignee: bool = False
    ) -> bool:
        if current_user.role in {UserRole.ADMIN, UserRole.AGENT}:
            return True
        if allow_assignee:
            return False
        return ticket.created_by_id == current_user.id

    def _ensure_editable(self, ticket: Ticket) -> None:
        if ticket.status in TERMINAL_STATUSES:
            raise TicketNotEditableError()

    def _to_response(self, ticket: Ticket) -> TicketResponse:
        comment_count = self.tickets.get_comment_count(ticket.id)
        assigned_to_name: str | None = None
        if ticket.assigned_to_id is not None:
            assignee = self.users.get_by_id(ticket.assigned_to_id)
            if assignee is not None:
                assigned_to_name = assignee.name
        return TicketResponse.model_validate(
            {
                "id": ticket.id,
                "ticket_number": ticket.ticket_number,
                "title": ticket.title,
                "description": ticket.description,
                "priority": ticket.priority,
                "status": ticket.status,
                "assigned_to_id": ticket.assigned_to_id,
                "assigned_to_name": assigned_to_name,
                "created_by_id": ticket.created_by_id,
                "created_at": ticket.created_at,
                "updated_at": ticket.updated_at,
                "comment_count": comment_count,
            }
        )
