"""Optional adapter for OpenAI-compatible chat-completions endpoints.

No network request is made until complete() is explicitly called.
Works with compatible local servers and hosted APIs; it is not a universal
adapter for providers with different protocols.
"""

from __future__ import annotations

import json
import os
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class OpenAICompatibleChatClient:
    """Minimal standard-library client with explicit endpoint and credentials."""

    def __init__(
        self,
        base_url: str,
        model: str,
        *,
        api_key: str | None = None,
        api_key_env: str | None = None,
        timeout: float = 60.0,
        opener: Callable[..., Any] | None = None,
    ) -> None:
        if not isinstance(base_url, str) or not base_url.startswith(("http://", "https://")):
            raise ValueError("base_url must be an explicit http:// or https:// URL.")
        if not isinstance(model, str) or not model.strip():
            raise ValueError("model must be a non-empty model identifier.")
        if timeout <= 0:
            raise ValueError("timeout must be positive.")
        if api_key and api_key_env:
            raise ValueError("Provide api_key or api_key_env, not both.")
        self.base_url = base_url.rstrip("/")
        self.model = model.strip()
        self.api_key = api_key if api_key is not None else (os.getenv(api_key_env) if api_key_env else None)
        self.timeout = timeout
        self.opener = opener or urlopen

    @property
    def endpoint(self) -> str:
        if self.base_url.endswith("/chat/completions"):
            return self.base_url
        return self.base_url + "/chat/completions"

    def complete(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> dict[str, Any]:
        if not isinstance(messages, list) or not messages:
            raise ValueError("messages must be a non-empty list.")
        for index, message in enumerate(messages):
            if not isinstance(message, dict) or not isinstance(message.get("role"), str) or not isinstance(message.get("content"), str):
                raise ValueError(f"messages[{index}] must contain string role and content fields.")
        if temperature is not None and not 0 <= temperature <= 2:
            raise ValueError("temperature must be between 0 and 2.")
        if max_tokens is not None and (isinstance(max_tokens, bool) or not isinstance(max_tokens, int) or max_tokens < 1):
            raise ValueError("max_tokens must be a positive integer.")

        payload: dict[str, Any] = {"model": self.model, "messages": messages}
        if temperature is not None:
            payload["temperature"] = temperature
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        headers = {"Content-Type": "application/json", "Accept": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        request = Request(self.endpoint, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")

        try:
            with self.opener(request, timeout=self.timeout) as response:
                body = response.read()
        except HTTPError as exc:
            detail = exc.read(1000).decode("utf-8", errors="replace")
            raise RuntimeError(f"Model endpoint returned HTTP {exc.code}: {detail}") from exc
        except URLError as exc:
            raise RuntimeError(f"Could not reach the explicitly configured model endpoint: {exc.reason}") from exc

        try:
            data = json.loads(body.decode("utf-8"))
            choice = data["choices"][0]
            content = choice["message"]["content"]
        except (UnicodeDecodeError, json.JSONDecodeError, KeyError, IndexError, TypeError) as exc:
            raise RuntimeError("Model endpoint returned an invalid chat-completions response.") from exc
        if not isinstance(content, str):
            raise RuntimeError("Model endpoint response content was not a string.")
        return {
            "model": data.get("model", self.model),
            "content": content,
            "usage": data.get("usage"),
            "finish_reason": choice.get("finish_reason"),
        }
