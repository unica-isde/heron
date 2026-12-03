import json
from typing import Any

import httpx
import pytest

from heron.ai.llm import LLMResponseError, LLMTransportError
from heron.ai.ollama import OllamaClient
from heron.config import Settings


class Server:
    """A fake Ollama server: answers with the scripted responses and records each request."""

    def __init__(self, *responses: httpx.Response) -> None:
        self.responses = list(responses)
        self.requests: list[dict[str, Any]] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(json.loads(request.content))
        return self.responses.pop(0)


def make_client(server: Server) -> OllamaClient:
    settings = Settings(ollama_model="test-model")
    return OllamaClient.from_settings(settings, transport=httpx.MockTransport(server))


def reply(text: str, done_reason: str = "stop") -> httpx.Response:
    body = {"model": "test-model", "message": {"role": "assistant", "content": text}}
    return httpx.Response(200, json=body | {"done": True, "done_reason": done_reason})


def test_the_sdk_sends_the_request_we_expect() -> None:
    server = Server(reply('{"ok": true}'))
    text = make_client(server).complete(system="s", user="u", json_schema={"type": "object"})
    assert text == '{"ok": true}'
    [request] = server.requests
    assert request["model"] == "test-model"
    assert request["messages"] == [
        {"role": "system", "content": "s"},
        {"role": "user", "content": "u"},
    ]
    assert request["format"] == {"type": "object"}
    assert request["stream"] is False


def test_no_format_without_a_schema() -> None:
    server = Server(reply("hi"))
    assert make_client(server).complete(system="s", user="u") == "hi"
    assert "format" not in server.requests[0]


def test_a_truncated_reply_raises() -> None:
    with pytest.raises(LLMResponseError) as error:
        make_client(Server(reply("{", done_reason="length"))).complete(system="s", user="u")
    assert error.value.reason == "MAX_TOKENS"


def test_an_unknown_model_is_a_transport_error() -> None:
    server = Server(httpx.Response(404, json={"error": "model 'test-model' not found"}))
    with pytest.raises(LLMTransportError, match="404"):
        make_client(server).complete(system="s", user="u")


def test_an_unreachable_server_is_a_transport_error() -> None:
    def refuse(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused")

    client = OllamaClient.from_settings(Settings(), transport=httpx.MockTransport(refuse))
    with pytest.raises(LLMTransportError, match="unreachable"):
        client.complete(system="s", user="u")


def test_embed_sends_every_text_in_one_request() -> None:
    vectors = {"model": "nomic-embed-text", "embeddings": [[1.0, 0.0], [0.0, 1.0]]}
    server = Server(httpx.Response(200, json=vectors))
    assert make_client(server).embed(["a", "b"]) == [[1.0, 0.0], [0.0, 1.0]]
    assert server.requests == [{"model": "nomic-embed-text", "input": ["a", "b"]}]
