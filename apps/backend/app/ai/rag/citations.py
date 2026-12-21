import re

from app.ai.rag.retrieve import RetrievedChunk
from app.ai.schemas import AssistantCitation

_MAX_ONELINER_LEN = 200
_MIN_EXCERPT_LEN = 12
_ORDERED_LIST_PREFIX = re.compile(r"^\d+\.\s+")


def citation_heading(source: str) -> str:
    label = source.strip()
    if " — " in label:
        return label.split(" — ", 1)[1].strip()
    name = label.removesuffix(".md")
    if name.lower().endswith(".markdown"):
        name = name[: -len(".markdown")]
    if re.match(r"^\d+_", name):
        name = name.split("_", 1)[1]
    return name.replace("_", " ").strip().title()


def _trim_to_word_boundary(text: str, max_len: int) -> str:
    if len(text) <= max_len:
        return text.strip()
    cut = text[:max_len].rstrip()
    if " " in cut:
        return cut.rsplit(" ", 1)[0].strip()
    return cut.strip()


def _normalize_line(line: str) -> str:
    line = line.strip()
    if not line or line.startswith("#"):
        return ""
    line = re.sub(r"^\s*[-*]\s+", "", line)
    line = _ORDERED_LIST_PREFIX.sub("", line)
    return re.sub(r"\s+", " ", line).strip()


def _is_substantive(text: str) -> bool:
    if len(text) < _MIN_EXCERPT_LEN:
        return False
    if re.fullmatch(r"\d+\.?", text):
        return False
    return True


def _first_substantive_line(text: str) -> str:
    cleaned = text.strip()
    for raw in cleaned.splitlines():
        line = _normalize_line(raw)
        if _is_substantive(line):
            return line
    compact = _normalize_line(re.sub(r"\s+", " ", cleaned))
    return compact if _is_substantive(compact) else ""


def _first_substantive_sentence(line: str) -> str | None:
    for part in re.split(r"(?<=[.!?])\s+", line):
        sentence = part.strip()
        if _is_substantive(sentence):
            return sentence
    return None


def citation_one_liner(text: str) -> str:
    """One complete sentence or line for display (no ellipsis)."""
    line = _first_substantive_line(text)
    if not line:
        return ""

    sentence = _first_substantive_sentence(line)
    if sentence:
        if len(sentence) <= _MAX_ONELINER_LEN:
            return sentence
        return _trim_to_word_boundary(sentence, _MAX_ONELINER_LEN)

    if len(line) <= _MAX_ONELINER_LEN:
        return line
    return _trim_to_word_boundary(line, _MAX_ONELINER_LEN)


def to_assistant_citation(chunk: RetrievedChunk, *, origin: str = "rag") -> AssistantCitation:
    return AssistantCitation(
        source=citation_heading(chunk.source),
        excerpt=citation_one_liner(chunk.text),
        origin=origin,
    )