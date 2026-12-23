from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class KnowledgeChunk:
    chunk_id: str
    source: str
    text: str
    document_type: str = "markdown"
    synthetic: bool = True


def chunk_markdown_document(source_name: str, content: str) -> list[KnowledgeChunk]:
    """Split a markdown file on level-2 headings; keep short files as one chunk."""
    normalized = content.strip()
    if not normalized:
        return []

    sections: list[tuple[str, str]] = []
    parts = normalized.split("\n## ")
    if len(parts) == 1:
        sections.append((source_name, normalized))
    else:
        preamble = parts[0].strip()
        if preamble:
            sections.append((source_name, preamble))
        for part in parts[1:]:
            block = part.strip()
            if not block:
                continue
            heading, _, _body = block.partition("\n")
            title = heading.strip()
            text = f"## {block}".strip()
            label = f"{source_name} — {title}" if title else source_name
            sections.append((label, text))

    chunks: list[KnowledgeChunk] = []
    for index, (label, text) in enumerate(sections):
        if len(text) < 40:
            continue
        chunk_id = f"{source_name}:{index}"
        chunks.append(
            KnowledgeChunk(
                chunk_id=chunk_id,
                source=label,
                text=text[:8000],
            )
        )
    return chunks


def chunk_markdown_files(directory: Path) -> list[KnowledgeChunk]:
    all_chunks: list[KnowledgeChunk] = []
    for path in sorted(directory.glob("*.md")):
        if path.name.lower() == "readme.md":
            continue
        content = path.read_text(encoding="utf-8")
        all_chunks.extend(chunk_markdown_document(path.name, content))
    return all_chunks


def chunk_markdown_tree(
    directory: Path,
    *,
    synthetic: bool = False,
    skip_names: frozenset[str] = frozenset(),
) -> list[KnowledgeChunk]:
    """Chunk all markdown under directory (recursive); skip _template-style files."""
    all_chunks: list[KnowledgeChunk] = []
    for path in sorted(directory.rglob("*.md")):
        if not path.is_file():
            continue
        if path.name.startswith("_") or path.name.lower() in skip_names:
            continue
        rel = path.relative_to(directory).as_posix()
        content = path.read_text(encoding="utf-8")
        for index, (label, text) in enumerate(
            _section_pairs(f"{rel} — {path.stem}" if rel != path.name else path.name, content)
        ):
            if len(text) < 40:
                continue
            chunk_id = f"{rel}:{index}"
            all_chunks.append(
                KnowledgeChunk(
                    chunk_id=chunk_id,
                    source=label,
                    text=text[:8000],
                    synthetic=synthetic,
                )
            )
    return all_chunks


def _section_pairs(source_name: str, content: str) -> list[tuple[str, str]]:
    normalized = content.strip()
    if not normalized:
        return []

    sections: list[tuple[str, str]] = []
    parts = normalized.split("\n## ")
    if len(parts) == 1:
        sections.append((source_name, normalized))
    else:
        preamble = parts[0].strip()
        if preamble:
            sections.append((source_name, preamble))
        for part in parts[1:]:
            block = part.strip()
            if not block:
                continue
            heading, _, _body = block.partition("\n")
            title = heading.strip()
            text = f"## {block}".strip()
            label = f"{source_name} — {title}" if title else source_name
            sections.append((label, text))
    return sections
