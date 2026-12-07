"""The investigation agent: a bounded loop in which the model calls read-only tools.

The model sees the analyst's question and the tool specs, asks for tool calls, receives
their results, and repeats until it gives a final answer or ``max_turns`` is used up.
"""

import hashlib
import json
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlsplit

from jsonschema import Draft202012Validator

from heron.ai.llm import NO_ARGUMENTS, ChatClient, Message, ToolSpec
from heron.models import ParsedEmail
from heron.scorer import triage


@dataclass(frozen=True)
class Tool:
    """The spec the model sees, and the code that runs when the model calls the tool."""

    spec: ToolSpec
    handler: Callable[[dict[str, Any]], str]  # the model's arguments in, JSON text out


def get_headers(email: ParsedEmail) -> Tool:
    """A read-only tool: the sender, reply-to domain, subject and authentication results."""

    def handler(_args: dict[str, Any]) -> str:
        fields = ("sender", "reply_to_domain", "subject", "auth_results")
        return json.dumps({name: getattr(email, name) for name in fields})

    spec = ToolSpec("get_headers", "The sender, reply-to, subject and auth results.", NO_ARGUMENTS)
    return Tool(spec, handler)


def list_links(email: ParsedEmail) -> Tool:
    """A read-only tool: every link in the message, with its host."""

    def handler(_args: dict[str, Any]) -> str:
        return json.dumps([{"url": url, "host": urlsplit(url).hostname} for url in email.links])

    return Tool(ToolSpec("list_links", "All links in the message.", NO_ARGUMENTS), handler)


def run_heuristics(email: ParsedEmail) -> Tool:
    """A read-only tool: the verdict, score and findings of the rule-based engine."""

    def handler(_args: dict[str, Any]) -> str:
        result = triage(email)
        findings = [f"{f.code}: {f.detail}" for f in result.findings]
        return json.dumps({"verdict": result.verdict, "score": result.score, "findings": findings})

    spec = ToolSpec("run_heuristics", "Run the rule-based triage engine.", NO_ARGUMENTS)
    return Tool(spec, handler)


def domain_intel() -> Tool:
    """Registration facts about a domain. An offline stub: the age is made up from the name.

    A real RDAP lookup could replace it behind the same interface.
    """

    def handler(args: dict[str, Any]) -> str:
        domain = str(args["domain"]).lower()
        age_days = int.from_bytes(hashlib.sha256(domain.encode()).digest()[:2]) % 4000
        return json.dumps(
            {"domain": domain, "age_days": age_days, "young": age_days < 30, "source": "stub"}
        )

    schema = {
        "type": "object",
        "properties": {"domain": {"type": "string", "description": "e.g. example.com"}},
        "required": ["domain"],
    }
    spec = ToolSpec("domain_intel", "How long ago a domain was registered.", schema)
    return Tool(spec, handler)


def make_default_tools(email: ParsedEmail) -> list[Tool]:
    """The read-only tools of an investigation of one email."""
    return [get_headers(email), list_links(email), run_heuristics(email), domain_intel()]


AGENT_SYSTEM_PROMPT = (
    "You are an assistant for security analysts investigating one suspicious email. "
    "Answer the question with the available tools; prefer tools over guessing. "
    "Give a short final answer that names the evidence."
)


class AgentError(RuntimeError):
    """The agent stopped without an answer: unknown tool, or no answer within the budget."""


def validate_arguments(schema: dict[str, Any], arguments: dict[str, Any]) -> list[str]:
    """The problems of the model's arguments, checked against the tool's JSON Schema.

    The arguments come from the model, so they are untrusted input.
    """
    return [error.message for error in Draft202012Validator(schema).iter_errors(arguments)]


def invoke(tool: Tool, arguments: dict[str, Any]) -> str:
    """Run one tool call. Bad arguments and a failing tool become the *result*, as JSON,
    so the model can correct itself instead of the whole investigation crashing."""
    problems = validate_arguments(tool.spec.parameters, arguments)
    if problems:
        return json.dumps({"error": "invalid arguments: " + "; ".join(problems)})
    try:
        return tool.handler(arguments)
    except Exception as exc:  # any tool failure goes back to the model, not up the stack
        return json.dumps({"error": f"{type(exc).__name__}: {exc}"})


def run_agent(question: str, tools: list[Tool], client: ChatClient, max_turns: int = 6) -> str:
    """The reason-act loop: the model calls tools until it answers, at most ``max_turns`` times."""
    registry = {tool.spec.name: tool for tool in tools}
    specs = [tool.spec for tool in tools]
    messages: list[Message] = [{"role": "user", "parts": [{"text": question}]}]
    for _turn in range(max_turns):
        turn = client.chat(system=AGENT_SYSTEM_PROMPT, messages=messages, tools=specs)
        if not turn.tool_calls:
            return turn.text
        messages.append({"role": "model", "parts": turn.raw_content or [{"text": turn.text}]})
        results = []
        for call in turn.tool_calls:
            tool = registry.get(call.name)
            if tool is None:
                raise AgentError(f"the model asked for an unknown tool: {call.name}")
            output = invoke(tool, call.arguments)
            response = {"id": call.id, "name": call.name, "response": {"result": output}}
            results.append({"functionResponse": response})
        messages.append({"role": "user", "parts": results})
    raise AgentError(f"no final answer after {max_turns} turns")
