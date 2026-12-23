from typing import Literal

from app.core.config import settings

RagCorpus = Literal["support", "internal"]

SUPPORT_CORPUS: RagCorpus = "support"
INTERNAL_CORPUS: RagCorpus = "internal"


def collection_name_for(corpus: RagCorpus) -> str:
    if corpus == INTERNAL_CORPUS:
        return settings.rag_internal_collection_name
    return settings.rag_collection_name


def normalize_corpus(value: str | None) -> RagCorpus:
    if value and value.strip().lower() == INTERNAL_CORPUS:
        return INTERNAL_CORPUS
    return SUPPORT_CORPUS