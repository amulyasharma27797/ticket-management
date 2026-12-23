"""Remove integration-test pollution: keep only the three default seed users and no tickets."""

from sqlalchemy import delete, select

from app.core.config import settings
from app.core.security import hash_password
from app.core.seed_accounts import DEFAULT_SEED_EMAILS, SEED_ACCOUNTS
from app.database.session import SessionLocal
from app.models.assistant_conversation import AssistantConversation, AssistantMessage
from app.models.session import AuthSession
from app.models.ticket import Ticket
from app.models.user import User
from app.repositories.user_repository import UserRepository


def ensure_seed_users(db) -> None:
    """Ensure admin, agent, and user@example.com exist (does not require SEED_USERS)."""
    users = UserRepository(db)
    password_hash = hash_password(settings.seed_user_password)
    for name, email, role in SEED_ACCOUNTS:
        if users.get_by_email(email) is None:
            users.create(name=name, email=email, password_hash=password_hash, role=role)


def cleanup_dev_database() -> dict[str, int]:
    """Delete all tickets and non-seed users; keep the three default seed accounts."""
    db = SessionLocal()
    try:
        seed_emails = tuple(DEFAULT_SEED_EMAILS)
        non_seed_ids = select(User.id).where(User.email.notin_(seed_emails))

        removed_messages = db.execute(delete(AssistantMessage)).rowcount or 0
        removed_conversations = db.execute(delete(AssistantConversation)).rowcount or 0
        removed_tickets = db.execute(delete(Ticket)).rowcount or 0
        removed_sessions = db.execute(
            delete(AuthSession).where(AuthSession.user_id.in_(non_seed_ids))
        ).rowcount or 0
        removed_users = db.execute(delete(User).where(User.email.notin_(seed_emails))).rowcount or 0

        ensure_seed_users(db)
        db.commit()

        return {
            "assistant_messages": removed_messages,
            "assistant_conversations": removed_conversations,
            "tickets": removed_tickets,
            "sessions": removed_sessions,
            "users": removed_users,
        }
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    stats = cleanup_dev_database()
    print("Cleanup complete:", stats)