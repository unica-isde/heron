import json
from typing import Any

import httpx
import pytest
from google.genai import types
from pydantic import SecretStr

from heron.ai.gemini import GeminiClient
from heron.ai.llm import LLMResponseError, LLMTransportError, ToolCall, ToolSpec
from heron.config import Settings

NO_WAIT = types.HttpRetryOptions(attempts=3, initial_delay=0.0, max_delay=0.0, jitter=0.0)


def reply(text: str, **extra: Any) -> dict[str, Any]:
    return {"candidates": [{"content": {"role": "model", "parts": [{"text": text}]}, **extra}]}


class Server:
    """A fake Gemini endpoint: answers with the scripted responses and records each request."""

    def __init__(self, *responses: httpx.Response) -> None:
        self.responses = list(responses)
        self.requests: list[dict[str, Any]] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(json.loads(request.content))
        return self.responses.pop(0)


def make_client(server: Server) -> GeminiClient:
    settings = Settings(gemini_api_key=SecretStr("test-key"), model="gemini-test")
    return GeminiClient.from_settings(
        settings, retry=NO_WAIT, transport=httpx.MockTransport(server)
    )


def test_the_sdk_sends_the_request_we_expect() -> None:
    server = Server(httpx.Response(200, json=reply('{"ok": true}')))
    text = make_client(server).complete(system="s", user="u", json_schema={"type": "object"})
    assert text == '{"ok": true}'
    [request] = server.requests
    assert request["systemInstruction"]["parts"] == [{"text": "s"}]
    assert request["contents"] == [{"role": "user", "parts": [{"text": "u"}]}]
    config = request["generationConfig"]
    assert config["responseMimeType"] == "application/json"
    assert config["responseJsonSchema"] == {"type": "object"}
    assert list(config["thinkingConfig"].values()) == ["LOW"]  # the SDK upper-cases it
    assert config["maxOutputTokens"] == 4096


def test_thought_parts_are_not_part_of_the_answer() -> None:
    parts = [{"text": "thinking...", "thought": True}, {"text": "answer"}]
    body = {"candidates": [{"content": {"role": "model", "parts": parts}}]}
    assert (
        make_client(Server(httpx.Response(200, json=body))).complete(system="s", user="u")
        == "answer"
    )


def test_a_server_error_is_retried_by_the_sdk() -> None:
    server = Server(httpx.Response(503), httpx.Response(200, json=reply("ok")))
    assert make_client(server).complete(system="s", user="u") == "ok"
    assert len(server.requests) == 2


def test_the_client_gives_up_after_the_last_attempt() -> None:
    server = Server(*[httpx.Response(429)] * 3)
    with pytest.raises(LLMTransportError, match="429"):
        make_client(server).complete(system="s", user="u")
    assert len(server.requests) == 3


def test_a_bad_request_is_not_retried() -> None:
    server = Server(httpx.Response(400, json={"error": {"code": 400, "message": "bad"}}))
    with pytest.raises(LLMTransportError, match="400"):
        make_client(server).complete(system="s", user="u")
    assert len(server.requests) == 1


@pytest.mark.parametrize(
    ("data", "reason"),
    [
        (reply("{", finishReason="MAX_TOKENS"), "MAX_TOKENS"),
        (reply("", finishReason="SAFETY"), "SAFETY"),
        ({"promptFeedback": {"blockReason": "SAFETY"}}, "BLOCKED"),
    ],
    ids=["truncated", "blocked-reply", "blocked-prompt"],
)
def test_unusable_replies_raise_a_typed_error(data: dict[str, Any], reason: str) -> None:
    with pytest.raises(LLMResponseError) as error:
        make_client(Server(httpx.Response(200, json=data))).complete(system="s", user="u")
    assert error.value.reason == reason


def test_from_settings_needs_a_key() -> None:
    with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
        GeminiClient.from_settings(Settings())
    settings = Settings(gemini_api_key=SecretStr("k"))
    assert isinstance(GeminiClient.from_settings(settings), GeminiClient)


def call_part(name: str, args: dict[str, Any], call_id: str | None) -> dict[str, Any]:
    call: dict[str, Any] = {"name": name, "args": args}
    if call_id:
        call["id"] = call_id
    return {"functionCall": call, "thoughtSignature": "c2ln"}  # base64, as on the wire


QUESTION = [{"role": "user", "parts": [{"text": "q"}]}]


def turn_with(*parts: dict[str, Any]) -> httpx.Response:
    return httpx.Response(
        200, json={"candidates": [{"content": {"role": "model", "parts": list(parts)}}]}
    )


def test_chat_declares_the_tools_and_returns_the_calls() -> None:
    part = call_part("domain_intel", {"domain": "example.net"}, "c1")
    server = Server(turn_with(part))
    spec = ToolSpec("domain_intel", "Domain age.", {"type": "object"})
    turn = make_client(server).chat(system="s", messages=QUESTION, tools=[spec])
    [declaration] = server.requests[0]["tools"][0]["functionDeclarations"]
    assert declaration["name"] == "domain_intel"
    assert {"type": "object"} in declaration.values()  # the arguments' JSON schema
    assert turn.tool_calls == (ToolCall("c1", "domain_intel", {"domain": "example.net"}),)
    assert turn.raw_content == [part]  # the thought signature goes back unchanged


def test_the_model_turn_goes_back_as_it_came() -> None:
    part = call_part("get_headers", {}, "c1")
    server = Server(turn_with(part), httpx.Response(200, json=reply("done")))
    client = make_client(server)
    turn = client.chat(system="s", messages=QUESTION, tools=[])
    history = [*QUESTION, {"role": "model", "parts": turn.raw_content}]
    client.chat(system="s", messages=history, tools=[])
    assert server.requests[1]["contents"][1] == {"role": "model", "parts": [part]}


def test_calls_without_an_id_get_distinct_ids() -> None:
    server = Server(
        turn_with(call_part("get_headers", {}, None), call_part("get_headers", {}, None))
    )
    first, second = make_client(server).chat(system="s", messages=QUESTION, tools=[]).tool_calls
    assert first.id != second.id
    assert "tools" not in server.requests[0]


def test_a_final_chat_turn_is_text_only() -> None:
    server = Server(httpx.Response(200, json=reply("It is phishing.")))
    turn = make_client(server).chat(system="s", messages=QUESTION, tools=[])
    assert (turn.text, turn.tool_calls) == ("It is phishing.", ())
