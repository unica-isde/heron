import json
from pathlib import Path

import pytest

from heron.ai.gemini import GeminiClient
from heron.ai.llm import MockLLMClient
from heron.cli import main
from heron.config import Settings

PRIZE = Path(__file__).parents[2] / "data" / "samples" / "prize-scam.eml"
VALID = json.dumps(
    {
        "verdict": "phishing",
        "confidence": 0.9,
        "indicators": ["reply_to_mismatch: replies go to amaz0n-rewards.net"],
        "recommended_action": "block the reply-to domain",
        "narrative": "A prize scam that collects personal data.",
    }
)


def use_mock(monkeypatch: pytest.MonkeyPatch, *script: str) -> None:
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    mock = MockLLMClient(list(script))

    def fake_from_settings(cls: type[GeminiClient], settings: Settings) -> MockLLMClient:
        return mock

    monkeypatch.setattr(GeminiClient, "from_settings", classmethod(fake_from_settings))


def test_without_a_key_assess_warns_and_keeps_the_heuristic_verdict(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main([str(PRIZE), "--assess"]) == 0
    captured = capsys.readouterr()
    assert "needs GEMINI_API_KEY" in captured.err
    assert "suspicious" in captured.out


def test_assess_prints_the_second_opinion(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    use_mock(monkeypatch, VALID)
    assert main([str(PRIZE), "--assess"]) == 0
    assert "AI second opinion: phishing (confidence 0.9)" in capsys.readouterr().out


def test_assess_adds_the_assessment_to_the_json(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    use_mock(monkeypatch, VALID)
    main([str(PRIZE), "--assess", "--json"])
    [row] = json.loads(capsys.readouterr().out)
    assert (row["verdict"], row["assessment"]["verdict"]) == ("suspicious", "phishing")


def test_a_failed_assessment_never_hides_the_heuristic_result(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    use_mock(monkeypatch, "not json", "still not json")
    assert main([str(PRIZE), "--assess"]) == 0
    captured = capsys.readouterr()
    assert "no AI assessment for prize-scam.eml" in captured.err
    assert "suspicious" in captured.out


def test_heron_ask_prints_the_answer_and_its_sources(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    use_mock(monkeypatch, "Ask the user not to scan it, then report it [1].")
    docs = str(PRIZE.parents[2] / "docs" / "playbooks")
    assert main(["ask", "staff scan a QR code to re-validate their mailbox", "--docs", docs]) == 0
    out = capsys.readouterr().out
    assert "report it [1]" in out
    assert "sources: qr-code-phishing.md#" in out


def test_heron_ask_needs_a_key(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["ask", "what is SPF?"]) == 2
    assert "needs GEMINI_API_KEY" in capsys.readouterr().err


def use_ollama(monkeypatch: pytest.MonkeyPatch, *script: str) -> MockLLMClient:
    """Ollama as the provider, with no key at all; the client is a scripted mock."""
    from heron.ai.ollama import OllamaClient

    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("HERON_LLM_PROVIDER", "ollama")
    mock = MockLLMClient(list(script))

    def fake_from_settings(cls: type[OllamaClient], settings: Settings) -> MockLLMClient:
        return mock

    monkeypatch.setattr(OllamaClient, "from_settings", classmethod(fake_from_settings))
    return mock


def test_assess_with_ollama_needs_no_key(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    use_ollama(monkeypatch, VALID)
    assert main([str(PRIZE), "--assess"]) == 0
    assert "AI second opinion: phishing" in capsys.readouterr().out


def test_heron_ask_with_ollama_needs_no_key(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    mock = use_ollama(monkeypatch, "Report it [1].")
    docs = str(Path(__file__).parents[2] / "docs" / "playbooks")
    assert main(["ask", "staff scan a QR code to re-validate their mailbox", "--docs", docs]) == 0
    assert "Report it [1]." in capsys.readouterr().out
    assert mock.seen_prompts  # the local model was called


def test_heron_ask_with_ollama_embeddings(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from heron.ai.ollama import OllamaClient

    class Local(MockLLMClient):
        def embed(self, texts: list[str]) -> list[list[float]]:
            return [[float("qr" in t.lower()), 1.0] for t in texts]

    mock = Local(["Report it [1]."])
    monkeypatch.setenv("HERON_LLM_PROVIDER", "ollama")
    monkeypatch.setenv("HERON_RETRIEVER", "embeddings")
    monkeypatch.setenv("HERON_MIN_SIMILARITY", "0.9")
    monkeypatch.setattr(OllamaClient, "from_settings", classmethod(lambda cls, s: mock))
    docs = str(Path(__file__).parents[2] / "docs" / "playbooks")
    assert main(["ask", "staff scan a QR code to re-validate their mailbox", "--docs", docs]) == 0
    out = capsys.readouterr().out
    assert "Report it [1]." in out
    assert "qr-code-phishing.md" in out  # the sources come from the embedding retriever
