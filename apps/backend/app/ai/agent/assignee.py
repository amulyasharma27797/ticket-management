from sqlalchemy.orm import Session

from app.models.enums import UserRole
from app.models.user import User
from app.repositories.user_repository import UserRepository


def resolve_assignee_by_name(db: Session, hint: str) -> tuple[User | None, str | None]:
    """Match registered team members by name (case-insensitive). Returns (user, error_message)."""
    needle = hint.strip().lower()
    if len(needle) < 2:
        return None, "Tell me the assignee's name (at least 2 characters)."

    repo = UserRepository(db)
    candidates = [
        member
        for member in repo.list_team_members()
        if member.role in {UserRole.USER, UserRole.AGENT, UserRole.ADMIN}
        and needle in member.name.lower()
    ]

    if not candidates:
        return None, f"No team member matches “{hint.strip()}”."

    if len(candidates) > 1:
        names = ", ".join(sorted({c.name for c in candidates[:5]}))
        return None, f"Several people match — be more specific. Examples: {names}."

    return candidates[0], None


def assignee_uuid(user: User) -> str:
    return str(user.id)