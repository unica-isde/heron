"""The LLM as one more dependency: protocols, and a scripted fake for the tests."""

from dataclasses import dataclass, field
from typing import Any, Protocol

Message = dict[str, Any]  # one turn of a conversation, in the provider's own shape


class LLMTransportError(RuntimeError):
    """The provider refused the request, or could not answer even after the retries."""


class LLMResponseError(RuntimeError):
    """The model answered, but the answer cannot be used: retrying will not help."""

    def __init__(self, reason: str, message: str) -> None:
        super().__init__(message)
        self.reason = reason  # MAX_TOKENS, SAFETY, ... or BLOCKED for a blocked prompt


@dataclass(frozen=True)
class ToolSpec:
    """A tool as the model sees it: a name, what it does, the JSON schema of its arguments."""

    name: str
    description: str
    parameters: dict[str, Any]


NO_ARGUMENTS: dict[str, Any] = {"type": "object", "properties": {}}


@dataclass(frozen=True)
class ToolCall:
    """One tool call the model asks for; ``id`` maps the result back to this call."""

    id: str
    name: str
    arguments: dict[str, Any]


@dataclass(frozen=True)
class AssistantTurn:
    """One reply of the model in a chat: text, tool calls, or both."""

    text: str
    tool_calls: tuple[ToolCall, ...] = ()
    raw_content: list[dict[str, Any]] = field(default_factory=list)  # echoed back unchanged


class LLMClient(Protocol):
    def complete(self, *, system: str, user: str, json_schema: dict[str, Any] | None = None) -> str:
        """Return the model's reply; with ``json_schema``, ask for JSON of that shape."""
        ...


class ChatClient(Protocol):
    def chat(self, *, system: str, messages: list[Message], tools: list[ToolSpec]) -> AssistantTurn:
        """One turn of a conversation in which the model may call the given tools."""
        ...


class Embedder(Protocol):
    def embed(self, texts: list[str]) -> list[list[float]]:
        """One vector per text, from an embedding model."""
        ...


@dataclass
class MockLLMClient:
    """Answers with the scripted replies, in order, and records every prompt.

    A ``str`` in the script answers ``complete``; an :class:`AssistantTurn` answers ``chat``.
    """

    script: list[str | AssistantTurn]
    seen_prompts: list[str] = field(default_factory=list)
    seen_schemas: list[dict[str, Any] | None] = field(default_factory=list)
    seen_messages: list[list[Message]] = field(default_factory=list)

    def _next(self) -> str | AssistantTurn:
        if not self.script:
            raise AssertionError("MockLLMClient script exhausted")
        return self.script.pop(0)

    def complete(self, *, system: str, user: str, json_schema: dict[str, Any] | None = None) -> str:
        self.seen_prompts.append(user)
        self.seen_schemas.append(json_schema)
        reply = self._next()
        if not isinstance(reply, str):
            raise AssertionError("the script has a chat turn where complete() was called")
        return reply

    def chat(self, *, system: str, messages: list[Message], tools: list[ToolSpec]) -> AssistantTurn:
        self.seen_messages.append(list(messages))  # a copy: the agent keeps appending
        reply = self._next()
        if not isinstance(reply, AssistantTurn):
            raise AssertionError("the script has a complete() reply where chat() was called")
        return reply
