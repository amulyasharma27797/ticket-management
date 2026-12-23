from pathlib import Path

from app.core.config import settings

_AI_PHASES_SUBDIR = Path("docs") / "ai-phases"
_DOCKER_DEFAULT = Path("/app/docs/ai-phases")


def _monorepo_root() -> Path:
    return Path(__file__).resolve().parents[4]


def resolve_internal_docs_dir() -> Path:
    if settings.internal_docs_path.strip():
        return Path(settings.internal_docs_path).expanduser().resolve()
    if _DOCKER_DEFAULT.is_dir():
        return _DOCKER_DEFAULT
    return (_monorepo_root() / _AI_PHASES_SUBDIR).resolve()


def internal_docs_status() -> dict:
    root = resolve_internal_docs_dir()
    if not root.is_dir():
        return {
            "configured": False,
            "path": str(root),
            "document_count": 0,
            "ready": False,
        }

    documents = sorted(
        str(p.relative_to(root)).replace("\\", "/")
        for p in root.rglob("*.md")
        if p.is_file() and not p.name.startswith("_")
    )
    return {
        "configured": True,
        "path": str(root),
        "document_count": len(documents),
        "ready": len(documents) > 0,
    }