import json
from typing import Any

import pytest

from heron.ai.agent import AgentError, Tool, get_headers, make_default_tools, run_agent
from heron.ai.llm import NO_ARGUMENTS, AssistantTurn, MockLLMClient, ToolCall, ToolSpec
from heron.models import ParsedEmail


def test_get_headers_returns_the_header_fields_as_json(phishing_email: ParsedEmail) -> None:
    tool = get_headers(phishing_email)
    headers = json.loads(tool.handler({}))
    assert tool.spec.name == "get_headers"
    assert headers["sender"] == "PayPal Support <security@paypa1-secure.net>"
    assert headers["auth_results"] == "spf=fail; dmarc=fail"


def test_the_tools_compute_real_values(phishing_email: ParsedEmail) -> None:
    tools = {tool.spec.name: tool for tool in make_default_tools(phishing_email)}
    heuristics = json.loads(tools["run_heuristics"].handler({}))
    assert heuristics["verdict"] == "phishing"
    assert "ip_link: http://192.0.2.44/login" in heuristics["findings"]
    [link] = json.loads(tools["list_links"].handler({}))
    assert link["host"] == "192.0.2.44"


def test_the_domain_intel_stub_is_deterministic(phishing_email: ParsedEmail) -> None:
    [tool] = [t for t in make_default_tools(phishing_email) if t.spec.name == "domain_intel"]
    first = tool.handler({"domain": "paypa1-secure.net"})
    assert first == tool.handler({"domain": "PAYPA1-secure.net"})
    assert json.loads(first)["source"] == "stub"


def call(name: str, arguments: dict[str, Any] | None = None, call_id: str = "c1") -> AssistantTurn:
    return AssistantTurn(text="", tool_calls=(ToolCall(call_id, name, arguments or {}),))


def last_result(client: MockLLMClient) -> dict[str, Any]:
    """The functionResponse that the agent sent in its last message."""
    response: dict[str, Any] = client.seen_messages[-1][-1]["parts"][0]["functionResponse"]
    return response


def test_the_agent_calls_a_tool_then_answers(phishing_email: ParsedEmail) -> None:
    client = MockLLMClient([call("get_headers"), AssistantTurn(text="SPF and DMARC fail.")])
    answer = run_agent("is the sender real?", make_default_tools(phishing_email), client)
    assert answer == "SPF and DMARC fail."
    result = last_result(client)
    assert (result["id"], result["name"]) == ("c1", "get_headers")  # mapped to its call
    assert "paypa1-secure.net" in result["response"]["result"]


def test_two_tools_then_an_answer(phishing_email: ParsedEmail) -> None:
    script: list[str | AssistantTurn] = [
        call("run_heuristics"),
        call("domain_intel", {"domain": "paypa1-secure.net"}, "c2"),
        AssistantTurn(text="Phishing: look-alike sender, failed DMARC."),
    ]
    client = MockLLMClient(script)
    assert run_agent("why?", make_default_tools(phishing_email), client).startswith("Phishing")
    assert len(client.seen_messages[-1]) == 5  # question, then (call, result) twice


def test_an_unknown_tool_stops_the_agent(phishing_email: ParsedEmail) -> None:
    client = MockLLMClient([call("delete_mailbox")])
    with pytest.raises(AgentError, match="unknown tool"):
        run_agent("q", make_default_tools(phishing_email), client)


def test_the_turn_budget_is_enforced(phishing_email: ParsedEmail) -> None:
    client = MockLLMClient([call("get_headers", call_id=f"c{i}") for i in range(3)])
    with pytest.raises(AgentError, match="no final answer after 3 turns"):
        run_agent("q", make_default_tools(phishing_email), client, max_turns=3)


@pytest.mark.parametrize(
    ("arguments", "problem"),
    [
        ({"domain": 42}, "42 is not of type 'string'"),
        ({}, "'domain' is a required property"),
    ],
    ids=["wrong-type", "missing"],
)
def test_bad_arguments_go_back_to_the_model(
    phishing_email: ParsedEmail, arguments: dict[str, Any], problem: str
) -> None:
    client = MockLLMClient([call("domain_intel", arguments), AssistantTurn(text="retrying")])
    assert run_agent("q", make_default_tools(phishing_email), client) == "retrying"
    assert problem in last_result(client)["response"]["result"]


def test_a_failing_tool_becomes_an_error_result() -> None:
    def broken(_args: dict[str, Any]) -> str:
        raise ValueError("lookup service down")

    tools = [Tool(ToolSpec("lookup", "Always fails.", NO_ARGUMENTS), broken)]
    client = MockLLMClient([call("lookup"), AssistantTurn(text="the lookup failed")])
    assert run_agent("q", tools, client) == "the lookup failed"
    assert "ValueError: lookup service down" in last_result(client)["response"]["result"]


def test_the_mock_refuses_a_reply_of_the_wrong_kind() -> None:
    with pytest.raises(AssertionError):
        MockLLMClient(["text"]).chat(system="s", messages=[], tools=[])
    with pytest.raises(AssertionError):
        MockLLMClient([AssistantTurn(text="t")]).complete(system="s", user="u")
