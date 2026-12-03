"""Retrieval-augmented answers over the SOC playbooks in ``docs/playbooks/``."""

import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

import bm25s  # type: ignore[import-untyped]  # no type hints

from heron.ai.llm import Embedder, LLMClient

_TOKEN_RE = re.compile(r"[a-z0-9_]+")
# very common words carry no topic: matching them would make every question
# "relevant" to some chunk, and defeat the refusal of off-topic questions
_STOP_WORDS_TEXT = """
a an and are as at be been but by can could do does did for from had has have how i
if in into is it its may me my no not of on or our should so than that the their
them then there these they this to us was we were what when where which who why will
with would you your before about after all any also more most one other some such
only own same very just now get got
"""
STOP_WORDS = frozenset(_STOP_WORDS_TEXT.split())


def tokens(text: str) -> list[str]:
    return [t for t in _TOKEN_RE.findall(text.lower()) if t not in STOP_WORDS and len(t) > 1]


@dataclass(frozen=True)
class Chunk:
    doc_id: str  # "<file name>#<section number>"
    text: str


@dataclass(frozen=True)
class RagAnswer:
    text: str
    sources: tuple[str, ...]  # the doc ids of the chunks given to the model


class Retriever(Protocol):
    def retrieve(self, query: str, k: int = 3) -> list[Chunk]: ...


def recall_at_k(retriever: Retriever, questions: list[tuple[str, set[str]]], k: int = 3) -> float:
    """The share of questions with at least one relevant document in the top ``k`` chunks."""
    hits = 0
    for question, relevant in questions:
        docs = {c.doc_id.split("#")[0] for c in retriever.retrieve(question, k=k)}
        hits += bool(docs & relevant)
    return hits / len(questions)


def load_markdown_chunks(root: Path) -> list[Chunk]:
    """One chunk per markdown section (a ``#`` to ``###`` heading and its text)."""
    chunks: list[Chunk] = []
    for path in sorted(root.rglob("*.md")):
        sections = re.split(r"\n(?=#{1,3} )", path.read_text(encoding="utf-8"))
        for i, section in enumerate(s for s in sections if s.strip()):
            chunks.append(Chunk(doc_id=f"{path.name}#{i}", text=section.strip()))
    return chunks


class KeywordRetriever:
    """BM25 lexical retrieval with the ``bm25s`` library (the Lucene variant of BM25).

    A chunk must share at least ``min_matched_terms`` distinct terms with the question, so
    a question that shares one incidental word with the corpus gets no context at all.
    """

    def __init__(self, chunks: list[Chunk], *, min_matched_terms: int = 2) -> None:
        self._chunks, self._min_matched = chunks, min_matched_terms
        self._terms = [set(tokens(c.text)) for c in chunks]
        self._index = bm25s.BM25()  # k1 = 1.5, b = 0.75
        self._index.index([tokens(c.text) for c in chunks], show_progress=False)

    def retrieve(self, query: str, k: int = 3) -> list[Chunk]:
        terms = set(tokens(query))
        if not terms or not self._chunks:
            return []
        n = len(self._chunks)  # rank every chunk, then keep the first k that pass the rule
        ids, scores = self._index.retrieve([sorted(terms)], k=n, show_progress=False)
        needed = min(self._min_matched, len(terms))
        hits = [
            self._chunks[i]
            for i, score in zip(ids[0], scores[0], strict=True)
            if score > 0 and len(terms & self._terms[i]) >= needed
        ]
        return hits[:k]


def cosine(a: list[float], b: list[float]) -> float:
    """Cosine similarity: 1 for vectors with the same direction, 0 for unrelated ones."""
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    norms = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return dot / norms if norms else 0.0


class EmbeddingRetriever:
    """Semantic retrieval: the chunks closest in meaning to the question.

    The chunks are embedded once, when the retriever is built; each question costs one
    more embedding. A chunk less similar than ``min_similarity`` is never returned, so an
    off-topic question gets no context at all.
    """

    def __init__(
        self, chunks: list[Chunk], embedder: Embedder, *, min_similarity: float = 0.65
    ) -> None:
        self._chunks, self._embedder, self._min_similarity = chunks, embedder, min_similarity
        self._vectors = embedder.embed([c.text for c in chunks]) if chunks else []

    def retrieve(self, query: str, k: int = 3) -> list[Chunk]:
        if not self._chunks:
            return []
        [question] = self._embedder.embed([query])
        scored = [
            (cosine(question, v), c) for v, c in zip(self._vectors, self._chunks, strict=True)
        ]
        scored.sort(key=lambda pair: -pair[0])
        return [chunk for score, chunk in scored[:k] if score >= self._min_similarity]


RAG_SYSTEM_PROMPT = (
    "Answer the analyst's question using ONLY the provided context chunks (SOC "
    "playbooks). Cite the chunks you used as [1], [2], ... If the context does not "
    "contain the answer, say so explicitly."
)


def answer(question: str, retriever: Retriever, client: LLMClient, k: int = 3) -> RagAnswer:
    """Retrieve, then ask the model to answer from the chunks only; no chunks, no call."""
    chunks = retriever.retrieve(question, k=k)
    if not chunks:
        return RagAnswer(text="No relevant playbook found.", sources=())
    context = "\n\n".join(f"[{i}] ({c.doc_id})\n{c.text}" for i, c in enumerate(chunks, start=1))
    text = client.complete(
        system=RAG_SYSTEM_PROMPT, user=f"Context:\n{context}\n\nQuestion: {question}"
    )
    return RagAnswer(text=text, sources=tuple(c.doc_id for c in chunks))
