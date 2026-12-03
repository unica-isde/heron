import json
from pathlib import Path

import pytest

from heron.ai.llm import MockLLMClient
from heron.ai.rag import (
    Chunk,
    EmbeddingRetriever,
    KeywordRetriever,
    answer,
    cosine,
    load_markdown_chunks,
    recall_at_k,
)


class FixedRetriever:
    """Always returns the same chunks, whatever the question."""

    def retrieve(self, query: str, k: int = 3) -> list[Chunk]:
        return [Chunk("spf.md#0", "SPF ..."), Chunk("qr.md#1", "QR codes ...")][:k]


def test_recall_at_k_counts_the_questions_whose_document_is_found() -> None:
    questions = [("spf?", {"spf.md"}), ("qr phishing?", {"qr.md", "x.md"}), ("pay?", {"pay.md"})]
    assert recall_at_k(FixedRetriever(), questions, k=3) == 2 / 3
    assert recall_at_k(FixedRetriever(), questions, k=1) == 1 / 3


PLAYBOOKS = Path(__file__).parents[2] / "docs" / "playbooks"


def test_the_playbooks_load_as_one_chunk_per_section() -> None:
    chunks = load_markdown_chunks(PLAYBOOKS)
    assert len({c.doc_id.split("#")[0] for c in chunks}) == 39
    assert all(c.text.startswith("#") for c in chunks if not c.doc_id.endswith("#0"))


def load_questions() -> list[tuple[str, set[str]]]:
    lines = (PLAYBOOKS.parents[1] / "evals" / "retrieval.jsonl").read_text().splitlines()
    rows = [json.loads(line) for line in lines]
    return [(row["question"], set(row["relevant"])) for row in rows]


def test_bm25_finds_the_qr_code_playbook() -> None:
    retriever = KeywordRetriever(load_markdown_chunks(PLAYBOOKS))
    top = retriever.retrieve("staff scan a QR code to re-validate their mailbox", k=3)
    assert top[0].doc_id.startswith("qr-code-phishing.md")


def test_an_unrelated_question_gets_no_chunks() -> None:
    retriever = KeywordRetriever(load_markdown_chunks(PLAYBOOKS))
    assert retriever.retrieve("what is the best pizza in Cagliari?") == []


def test_bm25_reaches_the_recall_gate_on_the_question_set() -> None:
    retriever = KeywordRetriever(load_markdown_chunks(PLAYBOOKS))
    assert recall_at_k(retriever, load_questions(), k=3) >= 0.85


def test_answer_cites_the_retrieved_chunks() -> None:
    client = MockLLMClient(["Isolate the mailbox [1]."])
    result = answer("what is SPF?", FixedRetriever(), client, k=2)
    assert result.sources == ("spf.md#0", "qr.md#1")
    assert "[1] (spf.md#0)" in client.seen_prompts[0]
    assert "Question: what is SPF?" in client.seen_prompts[0]


def test_no_chunks_means_no_model_call() -> None:
    client = MockLLMClient([])  # an empty script fails if the model is called
    retriever = KeywordRetriever(load_markdown_chunks(PLAYBOOKS))
    result = answer("what is the best pizza in Cagliari?", retriever, client)
    assert result.sources == ()
    assert client.seen_prompts == []


class TopicEmbedder:
    """A fake embedding model: one dimension per topic word, so meaning is under control."""

    TOPICS = ("password", "qr", "invoice")

    def __init__(self) -> None:
        self.calls = 0

    def embed(self, texts: list[str]) -> list[list[float]]:
        self.calls += 1
        return [[float(t in text.lower()) for t in self.TOPICS] for text in texts]


def test_cosine_is_one_for_the_same_direction_and_zero_for_unrelated_vectors() -> None:
    assert cosine([1.0, 1.0], [2.0, 2.0]) == pytest.approx(1.0)
    assert cosine([1.0, 0.0], [0.0, 3.0]) == 0.0


def test_the_embedding_retriever_ranks_by_meaning_and_embeds_the_chunks_once() -> None:
    chunks = [Chunk("pw.md#0", "Password reset steps"), Chunk("qr.md#0", "QR code lures")]
    embedder = TopicEmbedder()
    retriever = EmbeddingRetriever(chunks, embedder)
    assert [c.doc_id for c in retriever.retrieve("a QR code on a poster")] == ["qr.md#0"]
    assert [c.doc_id for c in retriever.retrieve("the password was stolen")] == ["pw.md#0"]
    assert embedder.calls == 3  # the chunks once, then one call per question


def test_nothing_below_the_threshold_is_returned() -> None:
    chunks = [Chunk("pw.md#0", "Password reset steps")]
    retriever = EmbeddingRetriever(chunks, TopicEmbedder())
    assert retriever.retrieve("what is the best pizza in Cagliari?") == []
