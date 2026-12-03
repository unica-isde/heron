"""The Ollama client: heron's LLMClient on a local model, through Ollama's SDK, ``ollama``.

No API key and no quota: the model runs on your machine, and no text leaves it.
"""

from typing import Any

import httpx
import ollama

from heron.ai.llm import LLMResponseError, LLMTransportError
from heron.config import Settings


class OllamaClient:
    """An LLMClient and an Embedder for a local Ollama server."""

    def __init__(
        self,
        sdk: ollama.Client,
        model: str,
        *,
        embedding_model: str = "nomic-embed-text",
        max_tokens: int = 4096,
    ) -> None:
        self._sdk, self._model, self._max_tokens = sdk, model, max_tokens
        self._embedding_model = embedding_model

    @classmethod
    def from_settings(
        cls,
        settings: Settings,
        *,
        transport: httpx.BaseTransport | None = None,  # tests replace the network here
    ) -> "OllamaClient":
        sdk = ollama.Client(
            host=settings.ollama_host,
            timeout=settings.ollama_timeout,  # local models are slow: generous, but not endless
            transport=transport,
        )
        return cls(sdk, settings.ollama_model, embedding_model=settings.ollama_embedding_model)

    def complete(self, *, system: str, user: str, json_schema: dict[str, Any] | None = None) -> str:
        """Return the model's reply; with ``json_schema``, Ollama constrains the output to it."""
        messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
        try:
            response = self._sdk.chat(
                model=self._model,
                messages=messages,
                format=json_schema,  # structured output, as with Gemini
                options={"num_predict": self._max_tokens},
            )
        except ollama.ResponseError as exc:  # the server answered with an error: unknown model ...
            raise LLMTransportError(f"Ollama error {exc.status_code}: {exc.error}") from exc
        except (ConnectionError, httpx.TransportError) as exc:  # no server, or a timeout
            raise LLMTransportError(f"Ollama unreachable: {exc}") from exc
        if response.done_reason == "length":
            raise LLMResponseError("MAX_TOKENS", "the reply was cut at num_predict")
        return response.message.content or ""

    def embed(self, texts: list[str]) -> list[list[float]]:
        """One vector per text, from the local embedding model, in a single request."""
        try:
            response = self._sdk.embed(model=self._embedding_model, input=texts)
        except ollama.ResponseError as exc:
            raise LLMTransportError(f"Ollama error {exc.status_code}: {exc.error}") from exc
        except (ConnectionError, httpx.TransportError) as exc:
            raise LLMTransportError(f"Ollama unreachable: {exc}") from exc
        return [list(vector) for vector in response.embeddings]
