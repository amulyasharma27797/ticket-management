from pathlib import Path

from app.core.config import settings

_KB_SUBDIR = "support_assistant_rag_knowledge_base"
_REPO_DATA = Path("data") / _KB_SUBDIR
_DOCKER_DEFAULT = Path(f"/app/data/{_KB_SUBDIR}")


def _monorepo_root() -> Path:
    # app/ai/knowledge_base.py -> apps/backend/app/ai -> ticket-management root
    return Path(__file__).resolve().parents[4]


def resolve_knowledge_base_dir() -> Path:
    if settings.knowledge_base_path.strip():
        return Path(settings.knowledge_base_path).expanduser().resolve()
    if _DOCKER_DEFAULT.is_dir():
        return _DOCKER_DEFAULT
    return (_monorepo_root() / _REPO_DATA).resolve()


def knowledge_base_status() -> dict:
    root = resolve_knowledge_base_dir()
    if not root.is_dir():
        return {
            "configured": False,
            "path": str(root),
            "document_count": 0,
            "ready": False,
        }

    documents = sorted(
        p.name for p in root.glob("*.md") if p.is_file() and p.name.lower() != "readme.md"
    )
    return {
        "configured": True,
        "path": str(root),
        "document_count": len(documents),
        "ready": len(documents) > 0,
    }
