from pathlib import Path

import pytest

from heron.ai.gemini import GeminiClient
from heron.ai.llm import AssistantTurn, MockLLMClient, ToolCall
from heron.cli import main
from heron.config import Settings

PAYPAL = Path(__file__).parents[2] / "data" / "samples" / "paypal-impersonation.eml"


def use_mock(monkeypatch: pytest.MonkeyPatch, *script: AssistantTurn) -> MockLLMClient:
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    mock = MockLLMClient(list(script))

    def fake_from_settings(cls: type[GeminiClient], settings: Settings) -> MockLLMClient:
        return mock

    monkeypatch.setattr(GeminiClient, "from_settings", classmethod(fake_from_settings))
    return mock


def test_investigate_runs_the_agent_on_one_file(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    run = AssistantTurn(text="", tool_calls=(ToolCall("c1", "run_heuristics", {}),))
    mock = use_mock(monkeypatch, run, AssistantTurn(text="Phishing: look-alike sender."))
    assert main(["investigate", str(PAYPAL)]) == 0
    assert "Phishing: look-alike sender." in capsys.readouterr().out
    result = mock.seen_messages[-1][-1]["parts"][0]["functionResponse"]["response"]["result"]
    assert '"verdict": "phishing"' in result


def test_an_agent_without_an_answer_is_exit_code_1(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    use_mock(monkeypatch, AssistantTurn(text="", tool_calls=(ToolCall("c1", "nope", {}),)))
    assert main(["investigate", str(PAYPAL)]) == 1
    assert "unknown tool" in capsys.readouterr().err


def test_investigate_needs_a_key_and_a_file(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["investigate", str(PAYPAL)]) == 2
    assert "needs GEMINI_API_KEY" in capsys.readouterr().err
    use_mock(monkeypatch)
    assert main(["investigate", "no-such.eml"]) == 2
    assert "no such file" in capsys.readouterr().err


def test_investigate_runs_on_gemini_only(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    use_mock(monkeypatch)
    monkeypatch.setenv("HERON_LLM_PROVIDER", "ollama")
    assert main(["investigate", str(PAYPAL)]) == 2
    assert "runs on Gemini only" in capsys.readouterr().err
